import random
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

# --- Constantes do Jogo ---
VALOR_MIN_PEQUENO_NEGOCIO = 6000
VALOR_EMPRESTIMO_INCREMENTO = 1000
TAXA_JUROS_EMPRESTIMO = 0.10  # 10%

# --- Classes do Jogo ---

@dataclass
class Cartao:
    nome: str
    descricao: str

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao
        }

@dataclass
class CartaoProfissao(Cartao):
    salario: int
    despesas_fixas: int
    passivos_iniciais: List[Dict[str, Any]]

    def __post_init__(self):
        gastos_passivos = sum(p.get('custo_mensal', 0) for p in self.passivos_iniciais)
        despesas_totais_display = self.despesas_fixas + gastos_passivos
        self.descricao = f"Salário: R${self.salario}, Despesas Totais: R${despesas_totais_display}"

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao,
            'salario': self.salario,
            'despesas_fixas': self.despesas_fixas,
            'passivos_iniciais': self.passivos_iniciais
        }

@dataclass
class CartaoPequenoNegocio(Cartao):
    custo: int
    renda_passiva: int

    def __post_init__(self):
        if not self.descricao:
            self.descricao = f"Custo: R${self.custo}, Renda Passiva: R${self.renda_passiva}"

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao,
            'custo': self.custo,
            'renda_passiva': self.renda_passiva,
            'tipo': 'pequeno_negocio'
        }

@dataclass
class CartaoGrandeNegocio(Cartao):
    custo: int
    renda_passiva: int

    def __post_init__(self):
        if not self.descricao:
            self.descricao = f"Custo: R${self.custo}, Renda Passiva: R${self.renda_passiva}"

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao,
            'custo': self.custo,
            'renda_passiva': self.renda_passiva,
            'tipo': 'grande_negocio'
        }

@dataclass
class CartaoMercado(Cartao):
    acao: str
    condicao: str = ""
    valor_venda: int = 0

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao,
            'acao': self.acao,
            'condicao': self.condicao,
            'valor_venda': self.valor_venda
        }

@dataclass
class CartaoCoisas(Cartao):
    custo: int
    acao: str

    def to_dict(self):
        return {
            'nome': self.nome,
            'descricao': self.descricao,
            'custo': self.custo,
            'acao': self.acao
        }

@dataclass
class Jogador:
    nome: str
    posicao: int = 0
    dinheiro: int = 0
    profissao: Optional[CartaoProfissao] = None
    renda_passiva: int = 0
    despesas_totais: int = 0
    ativos: List[Any] = field(default_factory=list)
    passivos: List[Dict[str, Any]] = field(default_factory=list)
    num_filhos: int = 0
    sonho_realizado: bool = False
    saiu_da_corrida_dos_ratos: bool = False
    sonho: Optional[CartaoGrandeNegocio] = None
    dados_caridade: int = 0
    turnos_perdidos: int = 0

    def calcular_fluxo_de_caixa_mensal(self):
        if self.profissao:
            return self.profissao.salario + self.renda_passiva - self.despesas_totais
        return 0

    def adicionar_ativo(self, ativo):
        self.ativos.append(ativo)
        if hasattr(ativo, 'renda_passiva'):
            self.renda_passiva += ativo.renda_passiva
        self.atualizar_despesas_totais()

    def remover_ativo(self, ativo):
        if ativo in self.ativos:
            self.ativos.remove(ativo)
            if hasattr(ativo, 'renda_passiva'):
                self.renda_passiva -= ativo.renda_passiva
            self.atualizar_despesas_totais()

    def adicionar_passivo(self, passivo):
        self.passivos.append(passivo)
        if 'custo_mensal' in passivo:
            self.despesas_totais += passivo['custo_mensal']
        self.atualizar_despesas_totais()

    def remover_passivo(self, passivo):
        if passivo in self.passivos:
            self.passivos.remove(passivo)
            if 'custo_mensal' in passivo:
                self.despesas_totais -= passivo['custo_mensal']
            self.atualizar_despesas_totais()

    def atualizar_despesas_totais(self):
        if self.profissao:
            self.despesas_totais = self.profissao.despesas_fixas
            self.despesas_totais += self.num_filhos * 100

            for passivo in self.passivos:
                if 'custo_mensal' in passivo:
                    self.despesas_totais += passivo['custo_mensal']

    def verificar_saida_corrida_dos_ratos(self):
        if self.renda_passiva > self.despesas_totais:
            self.saiu_da_corrida_dos_ratos = True
            return True
        return False

    def to_dict(self):
        return {
            'nome': self.nome,
            'posicao': self.posicao,
            'dinheiro': self.dinheiro,
            'profissao': self.profissao.to_dict() if self.profissao else None,
            'renda_passiva': self.renda_passiva,
            'despesas_totais': self.despesas_totais,
            'ativos': [ativo.to_dict() if hasattr(ativo, 'to_dict') else ativo for ativo in self.ativos],
            'passivos': self.passivos,
            'num_filhos': self.num_filhos,
            'sonho_realizado': self.sonho_realizado,
            'saiu_da_corrida_dos_ratos': self.saiu_da_corrida_dos_ratos,
            'sonho': self.sonho.to_dict() if self.sonho else None,
            'dados_caridade': self.dados_caridade,
            'turnos_perdidos': self.turnos_perdidos,
            'fluxo_caixa_mensal': self.calcular_fluxo_de_caixa_mensal()
        }

@dataclass
class Banco:
    dinheiro: int = 1000000000
    emprestimos_ativos: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)

    def dar_dinheiro(self, jogador: Jogador, valor: int):
        self.dinheiro -= valor
        jogador.dinheiro += valor
        return f"Banco deu R${valor} para {jogador.nome}."

    def receber_dinheiro(self, jogador: Jogador, valor: int):
        self.dinheiro += valor
        jogador.dinheiro -= valor
        return f"Banco recebeu R${valor} de {jogador.nome}."

    def conceder_emprestimo(self, jogador: Jogador, valor: int):
        if valor % VALOR_EMPRESTIMO_INCREMENTO != 0:
            return {"success": False, "message": "Empréstimos devem ser em múltiplos de R$1.000."}

        custo_mensal = valor * TAXA_JUROS_EMPRESTIMO
        emprestimo = {"nome": "Empréstimo Bancário", "valor": valor, "custo_mensal": custo_mensal}

        jogador.dinheiro += valor
        jogador.passivos.append(emprestimo)
        jogador.despesas_totais += custo_mensal

        if jogador.nome not in self.emprestimos_ativos:
            self.emprestimos_ativos[jogador.nome] = []
        self.emprestimos_ativos[jogador.nome].append(emprestimo)

        return {"success": True, "message": f"Banco concedeu empréstimo de R${valor} a {jogador.nome}. Custo mensal: R${custo_mensal}"}

    def quitar_emprestimo(self, jogador: Jogador, emprestimo_obj: Dict[str, Any]):
        if emprestimo_obj in jogador.passivos and jogador.dinheiro >= emprestimo_obj["valor"]:
            jogador.dinheiro -= emprestimo_obj["valor"]
            jogador.passivos.remove(emprestimo_obj)
            jogador.despesas_totais -= emprestimo_obj["custo_mensal"]
            if jogador.nome in self.emprestimos_ativos:
                self.emprestimos_ativos[jogador.nome].remove(emprestimo_obj)
            return {"success": True, "message": f"{jogador.nome} quitou um empréstimo de R${emprestimo_obj['valor']}."}
        elif emprestimo_obj not in jogador.passivos:
            return {"success": False, "message": "Empréstimo não encontrado."}
        else:
            return {"success": False, "message": f"{jogador.nome} não tem dinheiro suficiente para quitar este empréstimo."}

def rolar_dados(num_dados=1):
    return sum(random.randint(1, 6) for _ in range(num_dados))

