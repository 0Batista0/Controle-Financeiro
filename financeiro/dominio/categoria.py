class Categoria:
    def __init__(self, nome: str, tipo: str):
        if not nome or not nome.strip():
            raise ValueError("O nome da categoria não pode ser vazio.")
        
        tipo_limpo = tipo.strip().lower()
        if tipo_limpo not in ["receita", "despesa"]:
            raise ValueError("O tipo da categoria deve ser 'receita' ou 'despesa'.")

        self.nome = nome.strip()
        self.tipo = tipo_limpo