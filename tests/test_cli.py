from pi_harness.cli import main


def test_cli_runs_on_bundled_dataset(capsys):
    assert main(["data/cases.jsonl"]) == 0
    assert "Recall" in capsys.readouterr().out


def test_cli_fails_when_recall_below_threshold():
    assert main(["data/cases.jsonl", "--min-recall", "1.01"]) == 1
