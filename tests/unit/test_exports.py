"""Unit tests verifying editable DXF CAD and SVG exports."""

from pathlib import Path
import ezdxf
import pymupdf

from house_model.cad_export import export_dxf, export_pdf_pages_svg
from house_model.pdf_sync import sync_pdf


def test_dxf_export_layers_and_d14(tmp_path: Path) -> None:
    dxf_path = export_dxf(tmp_path / "plan.dxf")
    assert dxf_path.exists()
    doc = ezdxf.readfile(dxf_path)
    assert doc.header["$INSUNITS"] == 1
    assert "A-WALL-OUTR" in doc.layers
    assert "A-SOLAR-PV" in doc.layers
    texts = [e.dxf.text for e in doc.modelspace().query("TEXT")]
    assert any("D14" in t for t in texts)
    assert any("G1 13'-0\"" in t for t in texts)
    assert any("OHT-1" in t for t in texts)


def test_svg_export_from_pdf(tmp_path: Path) -> None:
    pdf_path = Path("outputs/plans/digitalized_floor_plan_LABELED.pdf")
    if pdf_path.exists():
        svgs = export_pdf_pages_svg(pdf_path, tmp_path, pages=(1,))
        assert len(svgs) == 1
        assert svgs[0].name == "page01_ground_floor_plan.svg"
        assert svgs[0].exists()
        assert "<svg" in svgs[0].read_text(encoding="utf-8")[:500]


def test_synced_pdf_contains_all_6_renders_and_page11_elevation() -> None:
    pdf_path = Path("outputs/plans/digitalized_floor_plan_LABELED.pdf")
    assert pdf_path.exists()
    doc = pymupdf.open(str(pdf_path))
    assert len(doc) == 22
    p1_txt = doc[0].get_text()
    assert "[R5]" in p1_txt
    assert "EX-R5" not in p1_txt
    assert "D13" not in p1_txt
    assert "OPEN ALCOVE" in p1_txt
    assert "MASTER" in doc[1].get_text()
    p11_txt = doc[10].get_text()
    assert "+26'-0\" G+1 Roof" in p11_txt
    assert "G2: 13'-0\"×6'-0\" GARDEN GATE" in p11_txt
    for pno, tag in ((11, "VIEW 1A"), (12, "VIEW 2A"), (13, "VIEW 3A"), (14, "VIEW 4A"), (15, "VIEW 5A")):
        page = doc[pno]
        assert tag in page.get_text()
        assert len(page.get_image_info(xrefs=True)) == 2
        assert " ? " not in page.get_text()
    assert "VIEW 6" in doc[16].get_text()
    assert len(doc[16].get_image_info(xrefs=True)) == 1
    doc.close()
    assert callable(sync_pdf)
