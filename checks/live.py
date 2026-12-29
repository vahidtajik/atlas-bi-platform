from pathlib import Path
import json

root = Path("bi/local")
for lang in ("FA","EN"):
    base = root / (lang+"-Live")
    project = json.loads((base/f"Atlas-{lang}-Live.pbip").read_text(encoding="utf-8-sig"))
    report = base / project["artifacts"][0]["report"]["path"]
    ref = json.loads((report/"definition.pbir").read_text(encoding="utf-8-sig"))
    model = report / ref["datasetReference"]["byPath"]["path"]
    live = json.loads((model/"modelReference.json").read_text(encoding="utf-8-sig"))
    assert live["connectionType"] == "analysisServicesDatabaseLive"
    assert live["connectionString"] == r"Data Source=localhost\SQL2022;Initial Catalog=AtlasProfit;Cube=Model"
    assert not (model/"model.bim").exists()
    assert not (model/".pbi/cache.abf").exists()
    assert len(list(report.rglob("page.json"))) == 2
    assert len(list(report.rglob("visual.json"))) == 23
    print(lang, "live model reference, pages and visual count OK")
