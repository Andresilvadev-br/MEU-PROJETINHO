"""Camadas do conjunto de texturas do mundo. Mudou aqui, rode 'texturas' de novo."""
NOMES = ["reboco", "reboco_velho", "tijolo", "telha", "ondulada", "metalica", "concreto", "veneziana",
         "aluminio", "porta", "portao", "enrolar", "vitrine", "predio_a", "predio_b", "predio_vidro",
         "cobogo", "azulejo", "calcada", "meio_fio", "chapisco", "paralelepipedo", "asfalto", "grama",
         "terra", "areia", "rocha", "canavial", "galvanizado", "madeira", "pintado", "predio_c"]
C = {n: i for i, n in enumerate(NOMES)}
EXTRA = {"calcada_lisa": 60, "cortina": 61, "laje": 62}; C.update(EXTRA)      # não brilham à noite como letreiro
LETREIRO0 = 32      # 16 camadas de 4 letreiros 512x128
PLACA0 = 48         # 2 camadas de 16 placas 128x128
PAINEL0 = 50        # 6 camadas de 2 painéis 512x256
OUTDOOR0 = 56       # 4 camadas de 2 outdoors 512x256
TOTAL = 64
LETREIROS = [   # texto, cor de fundo, cor da letra, linha menor
    ("PROJETINHO GARAGE", "#11181b", "#2fe07a", "oficina e dinamômetro"), ("POSTO AURORA", "#0d5c3a", "#ffe14a", "gasolina · etanol · diesel"), ("AUTO CENTER ZÉ PNEU", "#f2c200", "#161616", "pneus · alinhamento · balanceamento"), ("CONCESSIONÁRIA AURORA", "#f4f5f6", "#1d3f8f", "novos e seminovos"),
    ("NORDESTE PREPARAÇÕES", "#1b1b1f", "#ff5a1f", "turbo · injeção · pista"), ("FERRO-VELHO DO BIU", "#7c4a22", "#fff3d8", "peças usadas"), ("RETÍFICA CAPIBARI", "#26323a", "#e8eef2", "motores e cabeçotes"), ("FUNILARIA SÃO JORGE", "#b3261e", "#ffffff", "lataria e pintura"),
    ("BRILHO ESTÉTICA AUTOMOTIVA", "#0e2a4a", "#8fe3ff", "polimento · higienização"), ("GARAGEM DO TONHO", "#f7f7f2", "#b3261e", "carros usados"), ("RODAS & CIA", "#151515", "#f2f2f2", "rodas · pneus · acessórios"), ("ESTACIONAMENTO", "#1f6fd1", "#ffffff", "24 horas"),
    ("SUPERMERCADO DO POVO", "#d7261e", "#ffffff", "aberto todo dia"), ("PADARIA PÃO DE MEL", "#7a3e12", "#ffe9b8", "pão quentinho"), ("FARMÁCIA SAÚDE JÁ", "#0b7a4b", "#ffffff", "medicamentos"), ("LANCHONETE DA TIA NEIDE", "#f5a300", "#7a1010", "tapioca · cuscuz · caldo"),
    ("MERCADINHO SÃO JOSÉ", "#f7f0d0", "#0c4f9e", "secos e molhados"), ("BAR DO GALEGO", "#f2c200", "#0c3d2a", "cerveja gelada"), ("AÇOUGUE BOI BOM", "#ffffff", "#c01818", "carnes selecionadas"), ("SALÃO DA CIDA", "#e9489a", "#ffffff", "cabelo · unha"),
    ("CASA DAS TINTAS", "#1b50b8", "#ffe14a", "construção"), ("ARMAZÉM ARUÁ", "#ead9b0", "#5a2a10", "desde 1948"), ("LOJA DA MODA", "#101010", "#ffffff", "roupas · calçados"), ("ÓTICA VISÃO", "#e8f4ff", "#0b3b80", "óculos"),
    ("PAPELARIA ESCOLAR", "#ffffff", "#d7261e", "xerox · impressão"), ("ELETRO NORTE SUL", "#0b2a66", "#ffffff", "móveis e eletro"), ("LOTÉRICA SORTE", "#0a8f8a", "#ffe14a", "pague aqui"), ("CELULAR & CIA", "#2b2b2b", "#58e1ff", "assistência"),
    ("PIZZARIA NORDESTINA", "#8c1515", "#fff0c8", "forno a lenha"), ("SORVETERIA MARACUJÁ", "#ffcf33", "#6a1b7a", "sabores da terra"), ("DEPÓSITO ALIANÇA", "#d9d9d2", "#22384a", "material de construção"), ("BANCO DO VALE", "#0b4d3c", "#f3f3ee", "agência"),
    ("ESCOLA MUNICIPAL", "#ffffff", "#0c4f9e", "Prof. Paulo Aurora"), ("HOTEL BEIRA-RIO", "#22303a", "#e9d9a8", "restaurante"), ("CHURRASCARIA BOI NA BRASA", "#5a1208", "#ffd98a", "rodízio"), ("PET SHOP AMIGO", "#33a357", "#ffffff", "banho e tosa"),
    ("ACADEMIA FORÇA", "#141414", "#ffd400", "musculação"), ("CARTÓRIO", "#efe9d8", "#3a2a18", "1º ofício"), ("CLÍNICA VIDA", "#e9f7f2", "#0b7a6a", "consultas"), ("FERRAGENS SILVA", "#c8421a", "#ffffff", "parafusos · ferramentas"),
    ("TECIDOS CARUARÁ", "#f6e6d6", "#8a1f5c", "chita · renda"), ("LAVA JATO DO BETO", "#0a66c2", "#ffffff", "lavagem completa"), ("AUTO ELÉTRICA VOLTA", "#141c30", "#ffd400", "baterias"), ("AUTOPEÇAS MATA SUL", "#d7261e", "#ffe14a", "peças e acessórios"),
    ("USINA ARUÁ", "#e9e4d2", "#24502c", "açúcar e etanol"), ("GALPÃO 7", "#3b444a", "#f0f0ea", "logística"), ("POSTO DA MATA", "#c8421a", "#ffffff", "BR-932 km 4"), ("CALDO DE CANA", "#f3efd9", "#2f7a2c", "e pastel"),
]
PLACAS = ["pare", "40", "60", "80", "110", "lombada", "curva_d", "curva_e", "estacionar", "nao_estacionar", "rotatoria", "preferencia", "br", "pn", "km", "retorno",
          "marcador_d", "marcador_e", "pista_molhada", "declive", "ponte", "escola", "sentido", "30"]
PAINEIS = [[("Nova Aurora", "4 km"), ("Coqueiral do Sul", "11 km")], [("Nova Aurora", "2 km"), ("Praias", "7 km")], [("Centro", "↑"), ("Praias  PN-015", "↑")], [("Serra Fria", "8 km"), ("Engenho Novo", "6 km")],
           [("BR-932 Oeste", "↑"), ("Contorno", "→")], [("Bem-vindo a", ""), ("NOVA AURORA", "")], [("Coqueiral do Sul", "5 km"), ("Nova Aurora", "3 km")], [("Rio Aruá", "")], [("Volte sempre", ""), ("NOVA AURORA", "")], [("Posto", "500 m"), ("Restaurante", "500 m")], [("Retorno", "500 m")], [("Estrada do Engenho", "→")]]
OUTDOORS = [("SÃO JOÃO DE NOVA AURORA", "junho inteiro de forró", "#7a1430", "#ffd257"), ("ETANOL DA USINA ARUÁ", "energia que nasce aqui", "#1d5b2c", "#f4f1d8"), ("PROJETINHO GARAGE", "seu carro. suas regras.", "#0f1416", "#2fe07a"), ("PRAIA DO COQUEIRAL", "a 15 minutos daqui", "#0a7fa8", "#fff6d8"),
            ("AUTO CENTER ZÉ PNEU", "troque hoje, rode amanhã", "#f2c200", "#161616"), ("BANCO DO VALE", "crédito para o seu carro", "#0b4d3c", "#f3f3ee"), ("DIRIJA COM CUIDADO", "sua família espera você", "#f4f4f0", "#b3261e"), ("CAFÉ SERRA FRIA", "colhido na altitude", "#3a1e10", "#f3d9b0")]


def letreiro(k):
    """Camada e retângulo uv (u0, v0, u1, v1) do letreiro k."""
    return LETREIRO0 + k // 4, (0.0, (k % 4) / 4 + .004, 1.0, (k % 4 + 1) / 4 - .004)


def indice(texto): return next(i for i, l in enumerate(LETREIROS) if l[0].startswith(texto))
