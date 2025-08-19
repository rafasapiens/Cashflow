from flask import Blueprint, request, jsonify
import random
import uuid
from src.models.game import Jogador, Banco, rolar_dados
from src.models.cards import criar_baralhos

game_bp = Blueprint('game', __name__)

# Armazenamento em memória das sessões de jogo
game_sessions = {}

@game_bp.route('/create-game', methods=['POST'])
def create_game():
    """Cria uma nova sessão de jogo"""
    try:
        data = request.get_json()
        game_id = str(uuid.uuid4())
        
        # Criar baralhos
        baralhos = criar_baralhos()
        
        # Criar banco
        banco = Banco()
        
        # Inicializar sessão de jogo
        game_sessions[game_id] = {
            'id': game_id,
            'jogadores': [],
            'banco': banco,
            'baralhos': baralhos,
            'turno_atual': 0,
            'rodada': 1,
            'status': 'aguardando_jogadores',  # aguardando_jogadores, em_andamento, finalizado
            'vencedor': None,
            'log': []
        }
        
        return jsonify({
            'success': True,
            'game_id': game_id,
            'message': 'Jogo criado com sucesso!'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/join-game', methods=['POST'])
def join_game():
    """Adiciona um jogador ao jogo"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        player_name = data.get('player_name')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        
        if game['status'] != 'aguardando_jogadores':
            return jsonify({'success': False, 'message': 'Jogo já iniciado'}), 400
        
        if len(game['jogadores']) >= 4:
            return jsonify({'success': False, 'message': 'Jogo lotado (máximo 4 jogadores)'}), 400
        
        # Verificar se nome já existe
        for jogador in game['jogadores']:
            if jogador.nome == player_name:
                return jsonify({'success': False, 'message': 'Nome já em uso'}), 400
        
        # Criar jogador
        jogador = Jogador(nome=player_name)
        
        # Atribuir profissão aleatória
        profissao = random.choice(game['baralhos']['profissoes'])
        jogador.profissao = profissao
        jogador.dinheiro = profissao.salario
        jogador.despesas_totais = profissao.despesas_fixas
        
        # Adicionar passivos iniciais
        for passivo in profissao.passivos_iniciais:
            jogador.passivos.append(passivo)
            jogador.despesas_totais += passivo['custo_mensal']
        
        game['jogadores'].append(jogador)
        game['log'].append(f"{player_name} entrou no jogo como {profissao.nome}")
        
        return jsonify({
            'success': True,
            'message': f'{player_name} adicionado ao jogo!',
            'player': jogador.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/start-game', methods=['POST'])
def start_game():
    """Inicia o jogo"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        
        if len(game['jogadores']) < 2:
            return jsonify({'success': False, 'message': 'Mínimo 2 jogadores necessários'}), 400
        
        if game['status'] != 'aguardando_jogadores':
            return jsonify({'success': False, 'message': 'Jogo já iniciado'}), 400
        
        # Embaralhar ordem dos jogadores
        random.shuffle(game['jogadores'])
        
        # Cada jogador escolhe um sonho
        for jogador in game['jogadores']:
            sonho = random.choice(game['baralhos']['sonhos'])
            jogador.sonho = sonho
        
        game['status'] = 'em_andamento'
        game['log'].append("Jogo iniciado!")
        
        return jsonify({
            'success': True,
            'message': 'Jogo iniciado!',
            'game_state': get_game_state(game)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/game-state/<game_id>', methods=['GET'])
def get_game_state_route(game_id):
    """Retorna o estado atual do jogo"""
    try:
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        return jsonify({
            'success': True,
            'game_state': get_game_state(game)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/roll-dice', methods=['POST'])
def roll_dice():
    """Rola os dados para o jogador atual"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        
        if game['status'] != 'em_andamento':
            return jsonify({'success': False, 'message': 'Jogo não está em andamento'}), 400
        
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        # Verificar se jogador está perdendo turnos
        if jogador_atual.turnos_perdidos > 0:
            jogador_atual.turnos_perdidos -= 1
            game['log'].append(f"{jogador_atual.nome} perdeu um turno. Turnos restantes: {jogador_atual.turnos_perdidos}")
            next_turn(game)
            return jsonify({
                'success': True,
                'message': f'{jogador_atual.nome} perdeu um turno',
                'game_state': get_game_state(game)
            })
        
        # Processar fluxo de caixa mensal
        fluxo_caixa = jogador_atual.calcular_fluxo_de_caixa_mensal()
        if fluxo_caixa >= 0:
            game['banco'].dar_dinheiro(jogador_atual, fluxo_caixa)
            game['log'].append(f"{jogador_atual.nome} recebeu R${fluxo_caixa} de fluxo de caixa")
        else:
            game['banco'].receber_dinheiro(jogador_atual, abs(fluxo_caixa))
            game['log'].append(f"{jogador_atual.nome} pagou R${abs(fluxo_caixa)} de despesas")
        
        # Rolar dados
        num_dados = 3 if jogador_atual.dados_caridade > 0 else 1
        if jogador_atual.dados_caridade > 0:
            jogador_atual.dados_caridade -= 1
        
        if jogador_atual.saiu_da_corrida_dos_ratos:
            num_dados = 2  # Na trilha rápida usa 2 dados
        
        resultado_dados = rolar_dados(num_dados)
        
        # Mover jogador
        jogador_atual.posicao = (jogador_atual.posicao + resultado_dados) % 24
        
        game['log'].append(f"{jogador_atual.nome} rolou {resultado_dados} e moveu para posição {jogador_atual.posicao}")
        
        # Verificar se saiu da corrida dos ratos
        if not jogador_atual.saiu_da_corrida_dos_ratos and jogador_atual.verificar_saida_corrida_dos_ratos():
            jogador_atual.dinheiro += jogador_atual.renda_passiva * 100
            game['log'].append(f"🎉 {jogador_atual.nome} saiu da Corrida dos Ratos! Recebeu R${jogador_atual.renda_passiva * 100}")
        
        return jsonify({
            'success': True,
            'dice_result': resultado_dados,
            'new_position': jogador_atual.posicao,
            'game_state': get_game_state(game)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/draw-card', methods=['POST'])
def draw_card():
    """Compra uma carta baseada na posição do jogador"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        card_type = data.get('card_type')  # 'pequeno_negocio', 'grande_negocio', 'mercado', 'coisas'
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        if card_type in game['baralhos']:
            carta = random.choice(game['baralhos'][card_type])
            
            return jsonify({
                'success': True,
                'card': carta.to_dict(),
                'game_state': get_game_state(game)
            })
        else:
            return jsonify({'success': False, 'message': 'Tipo de carta inválido'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/buy-asset', methods=['POST'])
def buy_asset():
    """Compra um ativo (pequeno ou grande negócio)"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        asset_data = data.get('asset')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        custo = int(asset_data.get('custo', 0))
        renda_passiva = int(asset_data.get('renda_passiva', 0))
        
        if jogador_atual.dinheiro >= custo:
            jogador_atual.dinheiro -= custo
            
            # Criar objeto do ativo
            if asset_data.get('tipo') == 'pequeno_negocio':
                from src.models.game import CartaoPequenoNegocio
                ativo = CartaoPequenoNegocio(
                    asset_data['nome'],
                    asset_data['descricao'],
                    custo,
                    renda_passiva
                )
            else:
                from src.models.game import CartaoGrandeNegocio
                ativo = CartaoGrandeNegocio(
                    asset_data['nome'],
                    asset_data['descricao'],
                    custo,
                    renda_passiva
                )
            
            jogador_atual.adicionar_ativo(ativo)
            game['log'].append(f"{jogador_atual.nome} comprou {ativo.nome} por R${custo}")
            
            return jsonify({
                'success': True,
                'message': 'Ativo comprado com sucesso!',
                'game_state': get_game_state(game)
            })
        else:
            return jsonify({'success': False, 'message': 'Dinheiro insuficiente'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/pay-expense', methods=['POST'])
def pay_expense():
    """Paga uma despesa (carta de coisas)"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        expense_data = data.get('expense')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        custo = int(expense_data.get('custo', 0))
        
        if jogador_atual.dinheiro >= custo:
            jogador_atual.dinheiro -= custo
            # Algumas despesas podem aumentar despesas mensais
            jogador_atual.despesas_totais += int(custo * 0.01)  # 1% do custo vira despesa mensal
            game['log'].append(f"{jogador_atual.nome} pagou {expense_data['nome']} por R${custo}")
            
            return jsonify({
                'success': True,
                'message': 'Despesa paga!',
                'game_state': get_game_state(game)
            })
        else:
            return jsonify({'success': False, 'message': 'Dinheiro insuficiente'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/take-loan', methods=['POST'])
def take_loan():
    """Pega um empréstimo"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        amount = data.get('amount')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        result = game['banco'].conceder_emprestimo(jogador_atual, amount)
        
        if result['success']:
            game['log'].append(result['message'])
        
        return jsonify({
            'success': result['success'],
            'message': result['message'],
            'game_state': get_game_state(game)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/end-turn', methods=['POST'])
def end_turn():
    """Termina o turno do jogador atual"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        
        # Verificar condições de vitória
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        if jogador_atual.saiu_da_corrida_dos_ratos:
            # Na trilha rápida, verificar se comprou o sonho ou atingiu fluxo de caixa alto
            if jogador_atual.sonho_realizado or jogador_atual.calcular_fluxo_de_caixa_mensal() >= 50000:
                game['status'] = 'finalizado'
                game['vencedor'] = jogador_atual.nome
                game['log'].append(f"🏆 {jogador_atual.nome} venceu o jogo!")
                
                return jsonify({
                    'success': True,
                    'game_over': True,
                    'winner': jogador_atual.nome,
                    'game_state': get_game_state(game)
                })
        
        next_turn(game)
        
        return jsonify({
            'success': True,
            'game_state': get_game_state(game)
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@game_bp.route('/buy-dream', methods=['POST'])
def buy_dream():
    """Compra o sonho do jogador (apenas na trilha rápida)"""
    try:
        data = request.get_json()
        game_id = data.get('game_id')
        
        if game_id not in game_sessions:
            return jsonify({'success': False, 'message': 'Jogo não encontrado'}), 404
        
        game = game_sessions[game_id]
        jogador_atual = game['jogadores'][game['turno_atual']]
        
        if not jogador_atual.saiu_da_corrida_dos_ratos:
            return jsonify({'success': False, 'message': 'Você precisa estar na Trilha Rápida'}), 400
        
        if not jogador_atual.sonho:
            return jsonify({'success': False, 'message': 'Sonho não definido'}), 400
        
        if jogador_atual.dinheiro >= jogador_atual.sonho.custo:
            jogador_atual.dinheiro -= jogador_atual.sonho.custo
            jogador_atual.sonho_realizado = True
            game['log'].append(f"🎉 {jogador_atual.nome} realizou seu sonho: {jogador_atual.sonho.nome}!")
            
            # Verificar vitória
            game['status'] = 'finalizado'
            game['vencedor'] = jogador_atual.nome
            
            return jsonify({
                'success': True,
                'message': 'Sonho realizado! Você venceu!',
                'game_over': True,
                'winner': jogador_atual.nome,
                'game_state': get_game_state(game)
            })
        else:
            return jsonify({'success': False, 'message': 'Dinheiro insuficiente para comprar o sonho'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

def next_turn(game):
    """Avança para o próximo turno"""
    game['turno_atual'] = (game['turno_atual'] + 1) % len(game['jogadores'])
    if game['turno_atual'] == 0:
        game['rodada'] += 1

def get_game_state(game):
    """Retorna o estado atual do jogo"""
    return {
        'id': game['id'],
        'status': game['status'],
        'rodada': game['rodada'],
        'turno_atual': game['turno_atual'],
        'jogadores': [jogador.to_dict() for jogador in game['jogadores']],
        'jogador_atual': game['jogadores'][game['turno_atual']].nome if game['jogadores'] else None,
        'vencedor': game['vencedor'],
        'log': game['log'][-10:]  # Últimas 10 mensagens do log
    }



