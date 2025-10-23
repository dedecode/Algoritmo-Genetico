import random
import numpy as np
import matplotlib.pyplot as plt
from knapsack import knapsack 
import os 

# --- 1. CONFIGURAÇÃO ---
DIMENSOES = 20
POP_SIZE = 50           
GERACOES = 500          
TAXA_CROSSOVER = 0.8    
TAXA_MUTACAO = 0.02     
TAMANHO_TORNEIO = 3     
NUM_ELITE = 2           
NUM_EXECUCOES = 30      

# --- 2. CLASSE INDIVÍDUO ---
class Individuo:
    def __init__(self, genes):
        self.genes = genes
        self.fitness = 0
    def __repr__(self):
        return f"{self.genes} | fit={self.fitness}"

# --- 3. FUNÇÃO DE AVALIAÇÃO (FITNESS) ---
def calcular_fitness(genes):
    return knapsack(genes, dim=DIMENSOES)[0] 

# --- 4. OPERADORES GENÉTICOS ---
def selecao_torneio(populacao):
    torneio = random.sample(populacao, TAMANHO_TORNEIO)
    melhor = max(torneio, key=lambda ind: ind.fitness)
    return melhor

def crossover_um_ponto(pai1_genes, pai2_genes):
    ponto = random.randint(1, DIMENSOES - 1)
    filho1_genes = pai1_genes[:ponto] + pai2_genes[ponto:]
    filho2_genes = pai2_genes[:ponto] + pai1_genes[ponto:]
    return filho1_genes, filho2_genes

def crossover_dois_pontos(pai1_genes, pai2_genes):
    p1, p2 = sorted(random.sample(range(1, DIMENSOES), 2))
    filho1_genes = pai1_genes[:p1] + pai2_genes[p1:p2] + pai1_genes[p2:]
    filho2_genes = pai2_genes[:p1] + pai1_genes[p1:p2] + pai2_genes[p2:]
    return filho1_genes, filho2_genes

def crossover_uniforme(pai1_genes, pai2_genes):
    filho1_genes = []
    filho2_genes = []
    for i in range(DIMENSOES):
        if random.random() < 0.5:
            filho1_genes.append(pai1_genes[i])
            filho2_genes.append(pai2_genes[i])
        else:
            filho1_genes.append(pai2_genes[i])
            filho2_genes.append(pai1_genes[i])
    return filho1_genes, filho2_genes

def aplicar_crossover(pai1, pai2, tipo_crossover):
    if random.random() < TAXA_CROSSOVER:
        if tipo_crossover == 'um_ponto':
            f1, f2 = crossover_um_ponto(pai1.genes, pai2.genes)
        elif tipo_crossover == 'dois_pontos':
            f1, f2 = crossover_dois_pontos(pai1.genes, pai2.genes)
        elif tipo_crossover == 'uniforme':
            f1, f2 = crossover_uniforme(pai1.genes, pai2.genes)
        return Individuo(f1), Individuo(f2)
    else:
        return Individuo(pai1.genes.copy()), Individuo(pai2.genes.copy())

def mutacao_bit_flip(individuo):
    for i in range(DIMENSOES):
        if random.random() < TAXA_MUTACAO:
            individuo.genes[i] = 1 - individuo.genes[i]

# --- 5. FUNÇÃO PRINCIPAL DO AG ---
def executar_ag(tipo_crossover):
    populacao = [Individuo([random.randint(0, 1) for _ in range(DIMENSOES)]) for _ in range(POP_SIZE)]

    for ind in populacao:
        ind.fitness = calcular_fitness(ind.genes)

    historico_melhor_fitness = []

    for ger in range(GERACOES):
        populacao.sort(key=lambda ind: ind.fitness, reverse=True)
        historico_melhor_fitness.append(populacao[0].fitness)
        
        nova_populacao = populacao[:NUM_ELITE] # Elitismo

        while len(nova_populacao) < POP_SIZE:
            pai1 = selecao_torneio(populacao)
            pai2 = selecao_torneio(populacao)
            filho1, filho2 = aplicar_crossover(pai1, pai2, tipo_crossover)
            mutacao_bit_flip(filho1)
            mutacao_bit_flip(filho2)
            
            nova_populacao.append(filho1)
            if len(nova_populacao) < POP_SIZE:
                nova_populacao.append(filho2)
        
        for ind in nova_populacao[NUM_ELITE:]:
            ind.fitness = calcular_fitness(ind.genes)
        populacao = nova_populacao

    melhor_fitness_final = max(ind.fitness for ind in populacao)
    return melhor_fitness_final, historico_melhor_fitness

# --- 6. EXECUÇÃO DOS EXPERIMENTOS (30 VEZES) ---
if __name__ == "__main__":
    tipos_crossover = ['um_ponto', 'dois_pontos', 'uniforme']
    resultados_finais = {}
    historicos_convergencia = {}

    print("Iniciando execuções do AG (Pode demorar)...")

    for tipo_co in tipos_crossover:
        print(f"Executando 30x para Crossover: {tipo_co}...")
        lista_fitness_finais_execucao = []
        lista_historicos_execucao = []
        
        for i in range(NUM_EXECUCOES):
            fitness_final, historico = executar_ag(tipo_co)
            lista_fitness_finais_execucao.append(fitness_final)
            lista_historicos_execucao.append(historico)
            
        resultados_finais[tipo_co] = lista_fitness_finais_execucao
        historicos_convergencia[tipo_co] = np.mean(lista_historicos_execucao, axis=0)

    print("\nExecuções do AG concluídas.\n")

    # --- 7. ANÁLISE E GERAÇÃO DE SAÍDAS ---
    print("--- Tabela: Média e Desvio Padrão (Fitness Final) ---")
    for tipo, resultados in resultados_finais.items():
        print(f"AG Crossover {tipo.upper()}:")
        print(f"  Média:    {np.mean(resultados):.2f}")
        print(f"  Desvio:   {np.std(resultados):.2f}")
        print(f"  Melhor:   {np.max(resultados):.2f}\n")

    # Gráfico de Convergência
    plt.figure(figsize=(10, 6))
    for tipo, historico_medio in historicos_convergencia.items():
        plt.plot(historico_medio, label=f"AG CO {tipo}")
    plt.title("Gráfico de Convergência Médio (30 execuções)")
    plt.xlabel("Geração")
    plt.ylabel("Melhor Fitness Médio")
    plt.legend()
    plt.grid(True)
    plt.savefig("convergencia.png")
    print("Gráfico 'convergencia.png' salvo.")

    # Carregar dados da Atividade 3
    try:
        dados_hc_tradicional_atv3 = np.loadtxt("resultados_finais.txt")
        dados_hc_estocastico_atv3 = np.loadtxt("resultados_finais2.txt")
    except IOError as e:
        print(f"ERRO: Não encontrei os arquivos da Atividade 3 ('resultados_finais.txt', 'resultados_finais2.txt')")
        print("Por favor, execute o 'atividade3_hc.py' primeiro.")
        dados_hc_tradicional_atv3 = []
        dados_hc_estocastico_atv3 = []

    # Gerar Boxplot
    plt.figure(figsize=(12, 7))
    
    dados_boxplot = [
        resultados_finais['um_ponto'],
        resultados_finais['dois_pontos'],
        resultados_finais['uniforme'],
        dados_hc_tradicional_atv3,
        dados_hc_estocastico_atv3
    ]
    labels = [
        'AG CO Um Ponto', 
        'AG CO Dois Pontos', 
        'AG CO Uniforme',
        'HC Tradicional (Atv 3)',
        'HC Estocástico (Atv 3)'
    ]

    plt.boxplot(dados_boxplot, labels=labels)
    plt.title("Comparação de Desempenho (Fitness Final)")
    plt.ylabel("Fitness")
    plt.grid(True, axis='y', linestyle='--', alpha=0.7)
    plt.xticks(rotation=10)
    plt.tight_layout()
    plt.savefig("boxplot.png")
    print("Gráfico 'boxplot.png' salvo.")
    print("\n--- FIM ---")