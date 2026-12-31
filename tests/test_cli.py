from app.interface.cli import main


def test_cli_help_exits_cleanly(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["cli.py", "--help"])
    try:
        main()
    except SystemExit as exc:
        assert exc.code == 0
    captured = capsys.readouterr()
    assert "Kid-Safe AI Chatbot CLI" in captured.out

def test_cli_interactive_mock_session(monkeypatch, capsys):
    inputs = iter(["Why is the sky blue?", "/lang vi", "/reset", "/exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    monkeypatch.setattr("sys.argv", ["cli.py", "--provider", "mock", "--lang", "en"])
    main()
    captured = capsys.readouterr()
    assert "SAFE/ALLOW" in captured.out
