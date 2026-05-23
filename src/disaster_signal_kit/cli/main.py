"""DisasterSignalKit CLI（dsk）。"""

from __future__ import annotations

from pathlib import Path

import typer

from disaster_signal_kit.config import DEFAULT_GRID_SIZE_M
from disaster_signal_kit.services.analyze import analyze_bundle, analyze_file, write_hotspot_analysis
from disaster_signal_kit.services.export_csv import export_csv_file
from disaster_signal_kit.services.export_geojson import export_geojson_file
from disaster_signal_kit.services.normalize import (
    normalize_file,
    write_normalized_bundle,
)
from disaster_signal_kit.services.validate import validate_file

app = typer.Typer(
    name="dsk",
    help="DisasterSignalKit — 防災通報標準化與風險熱區分析",
    no_args_is_help=True,
)


def _resolve(path: str) -> Path:
    return Path(path).resolve()


@app.command("validate")
def validate(
    input_path: str = typer.Option(..., "--input", "-i", help="JSON 或 CSV 通報檔"),
) -> None:
    """驗證通報是否符合欄位與合法值規則。"""
    path = _resolve(input_path)
    if not path.exists():
        typer.echo(f"找不到檔案：{path}", err=True)
        raise typer.Exit(code=1)

    result = validate_file(path)
    if result.valid:
        typer.echo(f"驗證通過：{result.report_count} 筆通報")
        raise typer.Exit(code=0)

    typer.echo(f"驗證失敗：{len(result.errors)} 個錯誤", err=True)
    for err in result.errors:
        typer.echo(f"  [{err.location}] {err.message}", err=True)
    raise typer.Exit(code=1)


@app.command("normalize")
def normalize(
    input_path: str = typer.Option(..., "--input", "-i", help="CSV 或 JSON 通報檔"),
    output_path: str = typer.Option(
        "output/normalized_reports.json", "--output", "-o", help="輸出 JSON 路徑"
    ),
) -> None:
    """將輸入轉為標準 DisasterReport JSON。"""
    inp = _resolve(input_path)
    out = _resolve(output_path)
    if not inp.exists():
        typer.echo(f"找不到檔案：{inp}", err=True)
        raise typer.Exit(code=1)

    try:
        bundle, warnings = normalize_file(inp)
        write_normalized_bundle(bundle, out)
    except (ValueError, KeyError) as exc:
        typer.echo(f"正規化失敗：{exc}", err=True)
        raise typer.Exit(code=1) from exc

    for w in warnings:
        typer.echo(f"警告：{w}", err=True)
    typer.echo(f"已寫入 {out}（{bundle.report_count} 筆）")


@app.command("analyze")
def analyze(
    input_path: str = typer.Option(..., "--input", "-i", help="normalized_reports.json"),
    output_path: str = typer.Option("output/hotspots.json", "--output", "-o"),
    grid_m: int = typer.Option(DEFAULT_GRID_SIZE_M, "--grid-m", help="網格邊長（公尺）"),
) -> None:
    """執行 Lite Rule 熱區與風險分析。"""
    inp = _resolve(input_path)
    out = _resolve(output_path)
    if not inp.exists():
        typer.echo(f"找不到檔案：{inp}", err=True)
        raise typer.Exit(code=1)

    try:
        if inp.suffix.lower() == ".csv":
            bundle, _ = normalize_file(inp)
            analysis = analyze_bundle(bundle, grid_size_m=grid_m)
        else:
            analysis = analyze_file(inp, grid_size_m=grid_m)
        write_hotspot_analysis(analysis, out)
    except (ValueError, KeyError) as exc:
        typer.echo(f"分析失敗：{exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(
        f"已寫入 {out}（{analysis.meta.cell_count} 格，"
        f"{analysis.meta.hotspot_count} 個熱區）"
    )


@app.command("export-geojson")
def export_geojson(
    input_path: str = typer.Option(..., "--input", "-i", help="hotspots.json"),
    output_path: str = typer.Option("output/hotspots.geojson", "--output", "-o"),
) -> None:
    """將熱區分析結果匯出為 GeoJSON FeatureCollection。"""
    inp = _resolve(input_path)
    out = _resolve(output_path)
    if not inp.exists():
        typer.echo(f"找不到檔案：{inp}", err=True)
        raise typer.Exit(code=1)

    geojson = export_geojson_file(inp, out)
    typer.echo(f"已寫入 {out}（{len(geojson['features'])} 個 Feature）")


@app.command("demo")
def demo(
    input_path: str = typer.Option(
        "data/sample_reports.csv", "--input", "-i", help="來源 CSV 或 JSON"
    ),
    output: str = typer.Option("output", "--output", "-o", help="輸出目錄"),
    grid_m: int = typer.Option(DEFAULT_GRID_SIZE_M, "--grid-m", help="網格邊長（公尺）"),
) -> None:
    """一次執行 normalize → analyze → export-geojson → export-csv。"""
    inp = _resolve(input_path)
    out_dir = _resolve(output)
    if not inp.exists():
        typer.echo(f"找不到檔案：{inp}", err=True)
        raise typer.Exit(code=1)

    out_dir.mkdir(parents=True, exist_ok=True)
    normalized_path = out_dir / "normalized_reports.json"
    hotspots_path = out_dir / "hotspots.json"
    geojson_path = out_dir / "hotspots.geojson"
    csv_path = out_dir / "hotspots.csv"

    val = validate_file(inp)
    if not val.valid:
        typer.echo("輸入驗證失敗，中止 demo", err=True)
        for err in val.errors[:5]:
            typer.echo(f"  [{err.location}] {err.message}", err=True)
        raise typer.Exit(code=1)

    bundle, warnings = normalize_file(inp)
    write_normalized_bundle(bundle, normalized_path)
    for w in warnings:
        typer.echo(f"警告：{w}", err=True)

    analysis = analyze_bundle(bundle, grid_size_m=grid_m)
    write_hotspot_analysis(analysis, hotspots_path)
    export_geojson_file(hotspots_path, geojson_path)
    row_count = export_csv_file(hotspots_path, csv_path)

    typer.echo("Demo 完成：")
    typer.echo(f"  {normalized_path}")
    typer.echo(f"  {hotspots_path}")
    typer.echo(f"  {geojson_path}")
    typer.echo(f"  {csv_path}（{row_count} 列）")


if __name__ == "__main__":
    app()
