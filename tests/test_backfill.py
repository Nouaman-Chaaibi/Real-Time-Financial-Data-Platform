from src.ingestion.history.backfill_history import build_rows


def test_build_rows_convertit_les_millisecondes_en_secondes():
    data = {
        "prices": [[1_700_000_000_000, 10.0], [1_700_086_400_000, 11.0]],
        "market_caps": [[1_700_000_000_000, 1000.0], [1_700_086_400_000, 1100.0]],
        "total_volumes": [[1_700_000_000_000, 50.0], [1_700_086_400_000, 60.0]],
    }
    assert build_rows("bitcoin", data) == [
        ("bitcoin", 1_700_000_000, 10.0, 1000.0, 50.0),
        ("bitcoin", 1_700_086_400, 11.0, 1100.0, 60.0),
    ]
