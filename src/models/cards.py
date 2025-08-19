from src.models.game import (
    CartaoProfissao, CartaoPequenoNegocio, CartaoGrandeNegocio, 
    CartaoMercado, CartaoCoisas
)

def criar_baralhos():
    baralho_profissoes = [
        CartaoProfissao("Médico", "", 13200, 9650, [
            {"nome": "Hipoteca Casa", "valor": 202000, "custo_mensal": 1900},
            {"nome": "Dívidas Escolares", "valor": 150000, "custo_mensal": 750},
            {"nome": "Empréstimo Carro", "valor": 19000, "custo_mensal": 380},
            {"nome": "Cartão de Crédito", "valor": 9000, "custo_mensal": 270},
            {"nome": "Dívidas Varejo", "valor": 1000, "custo_mensal": 50}
        ]),
        CartaoProfissao("Professor", "", 3300, 2190, [
            {"nome": "Hipoteca Casa", "valor": 50000, "custo_mensal": 500},
            {"nome": "Dívidas Escolares", "valor": 12000, "custo_mensal": 60},
            {"nome": "Empréstimo Carro", "valor": 5000, "custo_mensal": 100},
            {"nome": "Cartão de Crédito", "valor": 3000, "custo_mensal": 90},
            {"nome": "Dívidas Varejo", "valor": 1000, "custo_mensal": 50}
        ])
    ]

    baralho_pequenos_negocios = [
        CartaoPequenoNegocio("Ações de Tec.", "Ações de empresa de tecnologia", 1000, 0),
        CartaoPequenoNegocio("Fundo Mútuo", "Fundo de investimento diversificado", 1000, 10),
        CartaoPequenoNegocio("Apartamento 2Q/1B", "Pequeno apartamento para alugar", 5000, 160),
        CartaoPequenoNegocio("Casa 3Q/2B", "Casa para alugar", 3000, 100)
    ]

    baralho_grandes_negocios = [
        CartaoGrandeNegocio("4-Plexos à Venda", "Proprietário em outro estado", 80000, 730),
        CartaoGrandeNegocio("Franquia de Pizza", "Pizzaria com tendência de alta", 500000, 5000),
        CartaoGrandeNegocio("Casa à Venda 3Q/2B", "Homem de negócios liquida esta casa", 70000, 300)
    ]

    baralho_mercado = [
        CartaoMercado("Comprador de Casa", "Oferta de compra", "casa", 135000),
        CartaoMercado("Crescem os Pequenos Negócios", "Aumento de renda", "negocio", 400)
    ]

    baralho_coisas = [
        CartaoCoisas("Cafezinho", "Um pequeno agrado", 5, "pagar"),
        CartaoCoisas("Jantar Fora", "Uma noite fora", 100, "pagar"),
        CartaoCoisas("Novo Celular", "Upgrade de tecnologia", 300, "pagar"),
        CartaoCoisas("Comprar TV Nova", "Nova TV para a sala", 1500, "pagar")
    ]

    baralho_sonhos = [
        CartaoGrandeNegocio("Safari na África", "Viaje com amigos", 126000, 0),
        CartaoGrandeNegocio("Cruzeiro no Mediterrâneo", "Visite portos da Europa", 100000, 0),
        CartaoGrandeNegocio("Festival de Cinema", "Festa com as estrelas", 125000, 0)
    ]

    baralho_grandes_negocios_rapida = [
        CartaoGrandeNegocio("Edifícios com 60 Apts", "Grande investimento", 300000, 8000),
        CartaoGrandeNegocio("Posto de Gasolina", "Invista em combustíveis", 200000, 5000)
    ]

    return {
        "profissoes": baralho_profissoes,
        "pequenos_negocios": baralho_pequenos_negocios,
        "grandes_negocios": baralho_grandes_negocios,
        "mercado": baralho_mercado,
        "coisas": baralho_coisas,
        "sonhos": baralho_sonhos,
        "grandes_negocios_rapida": baralho_grandes_negocios_rapida
    }

