// Estado global da aplicação
let gameState = {
    currentGameId: null,
    currentPlayer: null,
    gameData: null,
    currentCard: null
};

// Configuração da API
const API_BASE = '/api/game';

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    setupEventListeners();
    showScreen('home-screen');
}

function setupEventListeners() {
    // Botões da tela inicial
    document.getElementById('create-game-btn').addEventListener('click', () => {
        showModal('create-game-modal');
    });
    
    document.getElementById('join-game-btn').addEventListener('click', () => {
        showModal('join-game-modal');
    });
    
    // Confirmações dos modais
    document.getElementById('confirm-create-game').addEventListener('click', createGame);
    document.getElementById('confirm-join-game').addEventListener('click', joinGame);
    
    // Botões do lobby
    document.getElementById('start-game-btn').addEventListener('click', startGame);
    document.getElementById('leave-game-btn').addEventListener('click', leaveGame);
    document.getElementById('copy-game-id').addEventListener('click', copyGameId);
    
    // Botões do jogo
    document.getElementById('roll-dice-btn').addEventListener('click', rollDice);
    document.getElementById('end-turn-btn').addEventListener('click', endTurn);
    
    // Botão de novo jogo
    document.getElementById('new-game-btn').addEventListener('click', () => {
        closeModal('victory-modal');
        showScreen('home-screen');
        gameState = { currentGameId: null, currentPlayer: null, gameData: null, currentCard: null };
    });
    
    // Fechar modais ao clicar fora
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal(modal.id);
            }
        });
    });
}

// Funções de UI
function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    document.getElementById(screenId).classList.add('active');
}

function showModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    document.getElementById('toast-container').appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Funções de API
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        showLoading();
        
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        
        if (!result.success) {
            throw new Error(result.message || 'Erro na API');
        }
        
        return result;
    } catch (error) {
        showToast(error.message, 'error');
        throw error;
    } finally {
        hideLoading();
    }
}

// Funções do jogo
async function createGame() {
    const playerName = document.getElementById('player-name').value.trim();
    
    if (!playerName) {
        showToast('Por favor, digite seu nome', 'warning');
        return;
    }
    
    try {
        const result = await apiCall('/create-game', 'POST', {});
        gameState.currentGameId = result.game_id;
        
        // Entrar no jogo criado
        await joinGameWithId(result.game_id, playerName);
        
        closeModal('create-game-modal');
        showToast('Jogo criado com sucesso!', 'success');
    } catch (error) {
        console.error('Erro ao criar jogo:', error);
    }
}

async function joinGame() {
    const gameId = document.getElementById('join-game-id').value.trim();
    const playerName = document.getElementById('join-player-name').value.trim();
    
    if (!gameId || !playerName) {
        showToast('Por favor, preencha todos os campos', 'warning');
        return;
    }
    
    try {
        await joinGameWithId(gameId, playerName);
        closeModal('join-game-modal');
        showToast('Entrou no jogo com sucesso!', 'success');
    } catch (error) {
        console.error('Erro ao entrar no jogo:', error);
    }
}

async function joinGameWithId(gameId, playerName) {
    const result = await apiCall('/join-game', 'POST', {
        game_id: gameId,
        player_name: playerName
    });
    
    gameState.currentGameId = gameId;
    gameState.currentPlayer = playerName;
    
    showScreen('lobby-screen');
    document.getElementById('current-game-id').textContent = gameId;
    
    // Atualizar lista de jogadores
    await updateGameState();
    
    // Polling para atualizar o estado do jogo
    startGameStatePolling();
}

async function startGame() {
    try {
        const result = await apiCall('/start-game', 'POST', {
            game_id: gameState.currentGameId
        });
        
        gameState.gameData = result.game_state;
        showScreen('game-screen');
        updateGameDisplay();
        showToast('Jogo iniciado!', 'success');
    } catch (error) {
        console.error('Erro ao iniciar jogo:', error);
    }
}

function leaveGame() {
    gameState = { currentGameId: null, currentPlayer: null, gameData: null, currentCard: null };
    showScreen('home-screen');
    stopGameStatePolling();
    showToast('Você saiu do jogo', 'info');
}

function copyGameId() {
    const gameId = document.getElementById('current-game-id').textContent;
    navigator.clipboard.writeText(gameId).then(() => {
        showToast('ID do jogo copiado!', 'success');
    });
}

async function rollDice() {
    try {
        const result = await apiCall('/roll-dice', 'POST', {
            game_id: gameState.currentGameId
        });
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        
        showToast(`Você rolou ${result.dice_result}!`, 'info');
        
        // Determinar que tipo de carta mostrar baseado na posição
        const position = result.new_position;
        await handleBoardSpace(position);
        
        // Habilitar botão de terminar turno
        document.getElementById('end-turn-btn').disabled = false;
        document.getElementById('roll-dice-btn').disabled = true;
        
    } catch (error) {
        console.error('Erro ao rolar dados:', error);
    }
}

async function handleBoardSpace(position) {
    let cardType = null;
    
    // Determinar tipo de carta baseado na posição (simplificado)
    if ([3, 9, 15, 21].includes(position)) {
        // Espaços de oportunidade - escolher entre pequeno e grande negócio
        showOpportunityChoice();
        return;
    } else if ([6, 18].includes(position)) {
        cardType = 'mercado';
    } else if ([1, 7, 13, 19].includes(position)) {
        cardType = 'coisas';
    } else if (position === 5) {
        // Espaço de filho
        showToast('Você teve um filho! Suas despesas aumentaram.', 'info');
        await updateGameState();
        return;
    } else if (position === 11) {
        // Espaço de despedido
        showToast('Você foi despedido! Pague suas despesas totais.', 'warning');
        await updateGameState();
        return;
    } else if (position === 23) {
        // Espaço de caridade
        showCharityChoice();
        return;
    }
    
    if (cardType) {
        await drawCard(cardType);
    }
}

function showOpportunityChoice() {
    const cardDisplay = document.getElementById('current-card');
    const cardActions = document.getElementById('card-actions');
    
    cardDisplay.innerHTML = `
        <div class="card-content">
            <div class="card-title">🎯 Oportunidade!</div>
            <div class="card-description">Escolha seu investimento:</div>
        </div>
    `;
    cardDisplay.classList.add('has-card');
    
    cardActions.innerHTML = `
        <button class="btn btn-primary" onclick="drawCard('pequenos_negocios')">
            <i class="fas fa-store"></i>
            Pequeno Negócio
        </button>
        <button class="btn btn-secondary" onclick="drawCard('grandes_negocios')">
            <i class="fas fa-building"></i>
            Grande Negócio
        </button>
    `;
}

function showCharityChoice() {
    const cardDisplay = document.getElementById('current-card');
    const cardActions = document.getElementById('card-actions');
    
    cardDisplay.innerHTML = `
        <div class="card-content">
            <div class="card-title">❤️ Caridade</div>
            <div class="card-description">Deseja doar 10% da sua renda total para caridade? Você jogará com 3 dados por 3 turnos!</div>
        </div>
    `;
    cardDisplay.classList.add('has-card');
    
    cardActions.innerHTML = `
        <button class="btn btn-success" onclick="makeCharity(true)">
            <i class="fas fa-heart"></i>
            Doar (3 dados)
        </button>
        <button class="btn btn-secondary" onclick="makeCharity(false)">
            <i class="fas fa-times"></i>
            Não doar
        </button>
    `;
}

async function makeCharity(donate) {
    if (donate) {
        showToast('Você fez uma doação! Jogará com 3 dados por 3 turnos.', 'success');
    } else {
        showToast('Você decidiu não doar.', 'info');
    }
    
    clearCardDisplay();
    await updateGameState();
}

async function drawCard(cardType) {
    try {
        const result = await apiCall('/draw-card', 'POST', {
            game_id: gameState.currentGameId,
            card_type: cardType
        });
        
        gameState.currentCard = result.card;
        displayCard(result.card);
        
    } catch (error) {
        console.error('Erro ao comprar carta:', error);
    }
}

function displayCard(card) {
    const cardDisplay = document.getElementById('current-card');
    const cardActions = document.getElementById('card-actions');
    
    cardDisplay.innerHTML = `
        <div class="card-content">
            <div class="card-title">${card.nome}</div>
            <div class="card-description">${card.descricao}</div>
            ${card.custo ? `<div class="card-cost">Custo: R$${card.custo}</div>` : ''}
            ${card.renda_passiva ? `<div class="card-income">Renda Passiva: R$${card.renda_passiva}</div>` : ''}
            ${card.valor_venda ? `<div class="card-income">Valor de Venda: R$${card.valor_venda}</div>` : ''}
        </div>
    `;
    cardDisplay.classList.add('has-card');
    
    // Determinar ações disponíveis
    let actions = '';
    
    if (card.tipo === 'pequeno_negocio' || card.tipo === 'grande_negocio') {
        actions = `
            <button class="btn btn-success" onclick="buyAsset()">
                <i class="fas fa-shopping-cart"></i>
                Comprar (R$${card.custo})
            </button>
            <button class="btn btn-secondary" onclick="skipCard()">
                <i class="fas fa-times"></i>
                Pular
            </button>
        `;
    } else if (card.custo) {
        actions = `
            <button class="btn btn-danger" onclick="payExpense()">
                <i class="fas fa-credit-card"></i>
                Pagar (R$${card.custo})
            </button>
        `;
    } else {
        actions = `
            <button class="btn btn-primary" onclick="skipCard()">
                <i class="fas fa-check"></i>
                Continuar
            </button>
        `;
    }
    
    cardActions.innerHTML = actions;
}

async function buyAsset() {
    try {
        const result = await apiCall('/buy-asset', 'POST', {
            game_id: gameState.currentGameId,
            asset: gameState.currentCard
        });
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        clearCardDisplay();
        showToast('Ativo comprado com sucesso!', 'success');
        
    } catch (error) {
        console.error('Erro ao comprar ativo:', error);
    }
}

async function payExpense() {
    try {
        const result = await apiCall('/pay-expense', 'POST', {
            game_id: gameState.currentGameId,
            expense: gameState.currentCard
        });
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        clearCardDisplay();
        showToast('Despesa paga!', 'info');
        
    } catch (error) {
        console.error('Erro ao pagar despesa:', error);
    }
}

function skipCard() {
    clearCardDisplay();
    showToast('Carta ignorada', 'info');
}

function clearCardDisplay() {
    const cardDisplay = document.getElementById('current-card');
    const cardActions = document.getElementById('card-actions');
    
    cardDisplay.innerHTML = `
        <div class="no-card">
            <i class="fas fa-cards-blank"></i>
            <p>Nenhuma carta selecionada</p>
        </div>
    `;
    cardDisplay.classList.remove('has-card');
    cardActions.innerHTML = '';
    gameState.currentCard = null;
}

async function endTurn() {
    try {
        const result = await apiCall('/end-turn', 'POST', {
            game_id: gameState.currentGameId
        });
        
        if (result.game_over) {
            showVictoryModal(result.winner);
            return;
        }
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        clearCardDisplay();
        
        // Resetar botões
        document.getElementById('roll-dice-btn').disabled = false;
        document.getElementById('end-turn-btn').disabled = true;
        
        showToast('Turno terminado', 'info');
        
    } catch (error) {
        console.error('Erro ao terminar turno:', error);
    }
}

async function takeLoan() {
    const amount = prompt('Quanto você deseja pegar emprestado? (múltiplos de R$1.000)');
    
    if (!amount || isNaN(amount) || amount <= 0) {
        showToast('Valor inválido', 'warning');
        return;
    }
    
    try {
        const result = await apiCall('/take-loan', 'POST', {
            game_id: gameState.currentGameId,
            amount: parseInt(amount)
        });
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        showToast(result.message, 'success');
        
    } catch (error) {
        console.error('Erro ao pegar empréstimo:', error);
    }
}

async function buyDream() {
    try {
        const result = await apiCall('/buy-dream', 'POST', {
            game_id: gameState.currentGameId
        });
        
        if (result.game_over) {
            showVictoryModal(result.winner);
            return;
        }
        
        gameState.gameData = result.game_state;
        updateGameDisplay();
        showToast(result.message, 'success');
        
    } catch (error) {
        console.error('Erro ao comprar sonho:', error);
    }
}

function showVictoryModal(winner) {
    document.getElementById('victory-message').textContent = 
        winner === gameState.currentPlayer ? 
        'Parabéns! Você venceu o jogo!' : 
        `${winner} venceu o jogo!`;
    
    showModal('victory-modal');
}

// Funções de atualização da UI
async function updateGameState() {
    try {
        const result = await apiCall(`/game-state/${gameState.currentGameId}`);
        gameState.gameData = result.game_state;
        
        if (gameState.gameData.status === 'aguardando_jogadores') {
            updateLobby();
        } else if (gameState.gameData.status === 'em_andamento') {
            if (document.getElementById('game-screen').classList.contains('active')) {
                updateGameDisplay();
            } else {
                showScreen('game-screen');
                updateGameDisplay();
            }
        }
        
    } catch (error) {
        console.error('Erro ao atualizar estado do jogo:', error);
    }
}

function updateLobby() {
    const playersGrid = document.getElementById('players-grid');
    const startBtn = document.getElementById('start-game-btn');
    
    playersGrid.innerHTML = '';
    
    // Adicionar jogadores existentes
    gameState.gameData.jogadores.forEach(player => {
        const playerCard = document.createElement('div');
        playerCard.className = 'player-card';
        playerCard.innerHTML = `
            <div class="player-avatar">${player.nome.charAt(0).toUpperCase()}</div>
            <div class="player-name">${player.nome}</div>
            <div class="player-profession">${player.profissao ? player.profissao.nome : 'Aguardando...'}</div>
        `;
        playersGrid.appendChild(playerCard);
    });
    
    // Adicionar slots vazios
    for (let i = gameState.gameData.jogadores.length; i < 4; i++) {
        const emptyCard = document.createElement('div');
        emptyCard.className = 'player-card empty';
        emptyCard.innerHTML = `
            <div class="player-avatar">?</div>
            <div class="player-name">Aguardando jogador...</div>
        `;
        playersGrid.appendChild(emptyCard);
    }
    
    // Habilitar botão de iniciar se tiver pelo menos 2 jogadores
    startBtn.disabled = gameState.gameData.jogadores.length < 2;
}

function updateGameDisplay() {
    if (!gameState.gameData) return;
    
    // Atualizar informações do turno
    document.getElementById('current-round').textContent = gameState.gameData.rodada;
    document.getElementById('current-player').textContent = gameState.gameData.jogador_atual;
    
    // Encontrar dados do jogador atual
    const currentPlayerData = gameState.gameData.jogadores.find(p => p.nome === gameState.currentPlayer);
    
    if (currentPlayerData) {
        updatePlayerPanel(currentPlayerData);
        updatePlayerDream(currentPlayerData);
    }
    
    // Atualizar tabuleiro
    updateBoard();
    
    // Atualizar lista de todos os jogadores
    updateAllPlayersList();
    
    // Atualizar log
    updateGameLog();
    
    // Atualizar botões baseado no turno
    const isMyTurn = gameState.gameData.jogador_atual === gameState.currentPlayer;
    document.getElementById('roll-dice-btn').disabled = !isMyTurn;
    
    if (!isMyTurn) {
        document.getElementById('end-turn-btn').disabled = true;
        clearCardDisplay();
    }
}

function updatePlayerPanel(player) {
    document.getElementById('player-name-display').textContent = player.nome;
    document.getElementById('player-money').textContent = player.dinheiro.toLocaleString();
    document.getElementById('player-passive-income').textContent = player.renda_passiva.toLocaleString();
    document.getElementById('player-expenses').textContent = player.despesas_totais.toLocaleString();
    document.getElementById('player-cashflow').textContent = player.fluxo_caixa_mensal.toLocaleString();
    document.getElementById('player-profession').textContent = player.profissao ? player.profissao.nome : '-';
}

function updatePlayerDream(player) {
    const dreamPanel = document.getElementById('player-dream');
    
    if (player.sonho) {
        dreamPanel.innerHTML = `
            <div class="dream-title">🎯 Seu Sonho</div>
            <div><strong>${player.sonho.nome}</strong></div>
            <div class="dream-cost">Custo: R$${player.sonho.custo.toLocaleString()}</div>
            ${player.saiu_da_corrida_dos_ratos ? `
                <button class="btn btn-primary" onclick="buyDream()" style="margin-top: 10px;">
                    <i class="fas fa-star"></i>
                    Realizar Sonho
                </button>
            ` : ''}
        `;
        dreamPanel.style.display = 'block';
    } else {
        dreamPanel.style.display = 'none';
    }
}

function updateBoard() {
    const boardSpaces = document.getElementById('board-spaces');
    boardSpaces.innerHTML = '';
    
    // Criar 24 espaços do tabuleiro
    for (let i = 0; i < 24; i++) {
        const space = document.createElement('div');
        space.className = 'board-space';
        space.textContent = i;
        
        // Posicionar o espaço em círculo
        const angle = (i * 360 / 24) - 90; // -90 para começar no topo
        const radius = 180;
        const x = Math.cos(angle * Math.PI / 180) * radius;
        const y = Math.sin(angle * Math.PI / 180) * radius;
        
        space.style.left = `calc(50% + ${x}px - 15px)`;
        space.style.top = `calc(50% + ${y}px - 15px)`;
        
        // Verificar se algum jogador está neste espaço
        const playersHere = gameState.gameData.jogadores.filter(p => p.posicao === i);
        if (playersHere.length > 0) {
            space.classList.add('player-here');
            space.textContent = playersHere.map(p => p.nome.charAt(0)).join('');
        }
        
        boardSpaces.appendChild(space);
    }
}

function updateAllPlayersList() {
    const playersList = document.getElementById('all-players-list');
    playersList.innerHTML = '';
    
    gameState.gameData.jogadores.forEach(player => {
        const playerSummary = document.createElement('div');
        playerSummary.className = 'player-summary';
        
        if (player.nome === gameState.gameData.jogador_atual) {
            playerSummary.classList.add('current-turn');
        }
        
        if (player.saiu_da_corrida_dos_ratos) {
            playerSummary.classList.add('fast-track');
        }
        
        playerSummary.innerHTML = `
            <div class="player-summary-name">
                ${player.nome} ${player.saiu_da_corrida_dos_ratos ? '🏃‍♂️' : '🐭'}
            </div>
            <div class="player-summary-stats">
                💰 R$${player.dinheiro.toLocaleString()} | 
                📈 R$${player.renda_passiva.toLocaleString()} | 
                📊 R$${player.fluxo_caixa_mensal.toLocaleString()}
            </div>
        `;
        
        playersList.appendChild(playerSummary);
    });
}

function updateGameLog() {
    const logContent = document.getElementById('game-log-content');
    logContent.innerHTML = '';
    
    gameState.gameData.log.forEach(message => {
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.textContent = message;
        logContent.appendChild(logEntry);
    });
    
    // Scroll para o final
    logContent.scrollTop = logContent.scrollHeight;
}

// Polling para atualizar estado do jogo
let pollingInterval = null;

function startGameStatePolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }
    
    pollingInterval = setInterval(async () => {
        if (gameState.currentGameId) {
            await updateGameState();
        }
    }, 3000); // Atualizar a cada 3 segundos
}

function stopGameStatePolling() {
    if (pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
}

// Adicionar botão de empréstimo ao painel do jogador
document.addEventListener('DOMContentLoaded', function() {
    // Adicionar botão de empréstimo após o carregamento
    setTimeout(() => {
        const playerPanel = document.querySelector('.player-panel');
        if (playerPanel) {
            const loanButton = document.createElement('button');
            loanButton.className = 'btn btn-warning';
            loanButton.innerHTML = '<i class="fas fa-hand-holding-usd"></i> Pegar Empréstimo';
            loanButton.onclick = takeLoan;
            loanButton.style.marginTop = '15px';
            loanButton.style.width = '100%';
            playerPanel.appendChild(loanButton);
        }
    }, 1000);
});

