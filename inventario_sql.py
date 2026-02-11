import sqlite3
from typing import List, Optional


class Veiculo:
    def __init__(self, id: Optional[int] = None, marca: str = "", modelo: str = "", ano: int = 0, preco: float = 0.0):
        self.id = id
        self.marca = marca
        self.modelo = modelo
        self.ano = ano
        self.preco = preco

    def __str__(self):
        if self.id is not None:
            return f"#{self.id} - {self.marca} {self.modelo} ({self.ano}) - R$ {self.preco:,.2f}"
        return f"{self.marca} {self.modelo} ({self.ano}) - R$ {self.preco:,.2f}"

    @classmethod
    def from_row(cls, row: tuple) -> "Veiculo":
        return cls(id=row[0], marca=row[1], modelo=row[2], ano=row[3], preco=row[4])


# ------------------ BANCO DE DADOS ------------------ #

DB_NAME = "veiculos.db"


def get_connection():
    """Retorna conexão já configurada"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # permite acessar colunas por nome
    return conn


def criar_tabela():
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS veiculos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                marca TEXT NOT NULL,
                modelo TEXT NOT NULL,
                ano INTEGER NOT NULL,
                preco REAL NOT NULL
            )
        ''')
        conn.commit()


def adicionar_veiculo(v: Veiculo) -> int:
    """Retorna o ID do veículo inserido"""
    with get_connection() as conn:
        cursor = conn.execute(
            'INSERT INTO veiculos (marca, modelo, ano, preco) VALUES (?, ?, ?, ?)',
            (v.marca, v.modelo, v.ano, v.preco)
        )
        conn.commit()
        return cursor.lastrowid


def listar_veiculos() -> List[Veiculo]:
    with get_connection() as conn:
        cursor = conn.execute('SELECT * FROM veiculos ORDER BY marca, modelo, ano')
        return [Veiculo.from_row(row) for row in cursor.fetchall()]


def buscar_veiculo_por_id(id: int) -> Optional[Veiculo]:
    with get_connection() as conn:
        cursor = conn.execute('SELECT * FROM veiculos WHERE id = ?', (id,))
        row = cursor.fetchone()
        return Veiculo.from_row(row) if row else None


def remover_veiculo(id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute('DELETE FROM veiculos WHERE id = ?', (id,))
        conn.commit()
        return cursor.rowcount > 0


def modificar_veiculo(id: int, campo: str, novo_valor) -> bool:
    campos_validos = {'marca', 'modelo', 'ano', 'preco'}
    if campo not in campos_validos:
        return False

    with get_connection() as conn:
        query = f'UPDATE veiculos SET {campo} = ? WHERE id = ?'
        cursor = conn.execute(query, (novo_valor, id))
        conn.commit()
        return cursor.rowcount > 0


def comparar_veiculos(v1: Veiculo, v2: Veiculo):
    print(f"\nComparando:\n  {v1}\n  {v2}\n")

    if v1.marca == v2.marca and v1.modelo == v2.modelo:
        print("→ Mesma marca e modelo")
    else:
        print("→ Modelos diferentes")

    if v1.ano > v2.ano:
        print(f"→ {v1} é mais novo")
    elif v1.ano < v2.ano:
        print(f"→ {v2} é mais novo")
    else:
        print("→ Mesmo ano")

    if v1.preco > v2.preco:
        print(f"→ {v1} é mais caro")
    elif v1.preco < v2.preco:
        print(f"→ {v2} é mais caro")
    else:
        print("→ Mesmo preço")


# ------------------ INTERFACE ------------------ #

def mostrar_veiculos(veiculos: List[Veiculo]):
    if not veiculos:
        print("Nenhum veículo cadastrado.")
        return
    print("\nVeículos cadastrados:")
    for v in veiculos:
        print(f"  {v}")


def ler_int(mensagem: str) -> int:
    while True:
        try:
            return int(input(mensagem))
        except ValueError:
            print("Digite um número inteiro válido.")


def ler_float(mensagem: str) -> float:
    while True:
        try:
            return float(input(mensagem))
        except ValueError:
            print("Digite um número válido.")


def menu():
    criar_tabela()

    while True:
        print("\n=== Sistema de Veículos ===")
        print("1. Adicionar veículo")
        print("2. Listar veículos")
        print("3. Remover veículo")
        print("4. Modificar veículo")
        print("5. Comparar dois veículos")
        print("6. Sair")
        opcao = input("\nOpção → ").strip()

        if opcao == "1":
            marca = input("Marca: ").strip()
            modelo = input("Modelo: ").strip()
            ano = ler_int("Ano: ")
            preco = ler_float("Preço (R$): ")

            if preco < 0:
                print("Preço não pode ser negativo!")
                continue

            veiculo = Veiculo(marca=marca, modelo=modelo, ano=ano, preco=preco)
            novo_id = adicionar_veiculo(veiculo)
            print(f"\nVeículo adicionado com sucesso! ID: {novo_id}")

        elif opcao == "2":
            veiculos = listar_veiculos()
            mostrar_veiculos(veiculos)

        elif opcao in ("3", "4", "5"):
            veiculos = listar_veiculos()
            if not veiculos:
                print("Nenhum veículo para esta operação.")
                continue

            mostrar_veiculos(veiculos)

            if opcao == "3":
                id_rem = ler_int("ID do veículo a remover: ")
                if remover_veiculo(id_rem):
                    print("Veículo removido com sucesso.")
                else:
                    print("ID não encontrado.")

            elif opcao == "4":
                id_mod = ler_int("ID do veículo a modificar: ")
                if not buscar_veiculo_por_id(id_mod):
                    print("ID não encontrado.")
                    continue

                campo = input("Campo (marca/modelo/ano/preco): ").strip().lower()
                if campo not in {"marca", "modelo", "ano", "preco"}:
                    print("Campo inválido.")
                    continue

                if campo in ("ano", "preco"):
                    valor = ler_int("Novo valor: ") if campo == "ano" else ler_float("Novo valor: ")
                else:
                    valor = input(f"Novo {campo}: ").strip()

                if modificar_veiculo(id_mod, campo, valor):
                    print(f"{campo.capitalize()} alterado com sucesso!")
                else:
                    print("Falha ao modificar.")

            elif opcao == "5":
                if len(veiculos) < 2:
                    print("É necessário ter pelo menos 2 veículos.")
                    continue

                id1 = ler_int("ID do 1º veículo: ")
                id2 = ler_int("ID do 2º veículo: ")

                v1 = buscar_veiculo_por_id(id1)
                v2 = buscar_veiculo_por_id(id2)

                if not v1 or not v2:
                    print("Um ou ambos os IDs não existem.")
                    continue

                comparar_veiculos(v1, v2)

        elif opcao == "6":
            print("Saindo...")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()
