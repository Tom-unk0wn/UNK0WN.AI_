from app.tools import code_review

def test_python_ast_success():
    assert "analyse AST réussie" in code_review("print('ok')", "python")

def test_python_ast_error():
    assert "Erreur de syntaxe" in code_review("def nope(:", "python")

def test_shell_true_warning():
    assert "injection de commandes" in code_review("subprocess.run(cmd, shell=True)", "python")
