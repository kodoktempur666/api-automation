from pathlib import Path


def test_env_example_documents_required_configuration_keys():
    env_example = Path(".env.example").read_text()

    assert "STRIPE_API_KEY=" in env_example
    assert "STRIPE_BASE_URL=" in env_example
    assert "PERFORMANCE_THRESHOLD_MS=" in env_example
    assert "sk_test_" in env_example


def test_gitignore_prevents_committing_real_env_files():
    gitignore = Path(".gitignore").read_text()

    assert ".env" in gitignore
    assert "!.env.example" in gitignore
