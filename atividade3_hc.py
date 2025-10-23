import copy
import random
import numpy as np
import sys
from knapsack import knapsack # Importa a função fitness

def gerar_vizinhos_knapsack(solucao, n_vizinhos=10):
    vizinhos = []
    n_itens = len(solucao)
    sorted_pos = []
    
    for i in range(n_vizinhos):
        pos = random.randint(0, n_itens - 1)
        if pos in sorted_pos:
            continue

        vizinho = solucao.copy()
        vizinho[pos] = 1 - vizinho[pos]  # Flip do bit
        vizinhos.append(vizinho)
        sorted_pos.append(pos)

    return vizinhos

class HillClimbing:
    def __init__(self, funcao_fitness, gerar_vizinhos, maximizar=True):
        self.funcao_fitness = funcao_fitness
        self.gerar_vizinhos = gerar_vizinhos
        self.maximizar = maximizar
        self.historico = []

    def executar(self, solucao_inicial, max_iteracoes=1000, verbose=False, estocastico=False, probabilidade_pior=0.1):
        solucao_atual = copy.deepcopy(solucao_inicial)
        fitness_atual = self.funcao_fitness(solucao_atual)
        self.historico = [fitness_atual]
        iteracao = 0

        while iteracao < max_iteracoes:
            iteracao += 1
            vizinhos = self.gerar_vizinhos(solucao_atual)
            melhor_vizinho = None
            melhor_fitness_vizinho = fitness_atual

            for vizinho in vizinhos:
                fitness_vizinho = self.funcao_fitness(vizinho)
                eh_melhor = (
                    fitness_vizinho > melhor_fitness_vizinho
                    if self.maximizar
                    else fitness_vizinho < melhor_fitness_vizinho
                )

                if eh_melhor:
                    melhor_vizinho = vizinho
                    melhor_fitness_vizinho = fitness_vizinho
                elif estocastico and random.random() < probabilidade_pior:
                    melhor_vizinho = vizinho
                    melhor_fitness_vizinho = fitness_vizinho
                    break 

            if melhor_vizinho is not None:
                solucao_atual = copy.deepcopy(melhor_vizinho)
                fitness_atual = melhor_fitness_vizinho
            else:
                break
            self.historico.append(fitness_atual)

        return solucao_atual, fitness_atual, self.historico

if __name__ == "__main__":
    DIM = 20
    MAX_ITERACOES_HC = 200 # Iterações para o HC
    NUM_EXECUCOES_HC = 30 # 30 execuções

    print("\n=== EXECUTANDO HILL CLIMBING PADRÃO (ATIVIDADE 3) ===")
    melhores_fitness_padrao = []
    for i in range(NUM_EXECUCOES_HC):
        solucao_inicial = [random.randint(0, 1) for _ in range(DIM)]
        hill_climbing = HillClimbing(
            funcao_fitness=lambda sol: knapsack(sol, dim=DIM)[0],
            gerar_vizinhos=gerar_vizinhos_knapsack,
            maximizar=True,
        )
        _, melhor_fitness, _ = hill_climbing.executar(
            solucao_inicial, max_iteracoes=MAX_ITERACOES_HC, verbose=False
        )
        melhores_fitness_padrao.append(melhor_fitness)

    np.savetxt("resultados_finais.txt", melhores_fitness_padrao, fmt='%d')
    print("Resultados do HC Padrão salvos em 'resultados_finais.txt'")
    print(f"Média (Padrão): {np.mean(melhores_fitness_padrao):.2f}")
    print(f"Desvio (Padrão): {np.std(melhores_fitness_padrao):.2f}")

    print("\n=== EXECUTANDO HILL CLIMBING ESTOCÁSTICO (ATIVIDADE 3) ===")
    melhores_fitness_estocastico = []
    for i in range(NUM_EXECUCOES_HC):
        solucao_inicial = [random.randint(0, 1) for _ in range(DIM)]
        hill_climbing_estocastico = HillClimbing(
            funcao_fitness=lambda sol: knapsack(sol, dim=DIM)[0],
            gerar_vizinhos=gerar_vizinhos_knapsack,
            maximizar=True,
        )
        _, melhor_fitness, _ = hill_climbing_estocastico.executar(
            solucao_inicial, max_iteracoes=MAX_ITERACOES_HC, verbose=False, estocastico=True, probabilidade_pior=0.05
        )
        melhores_fitness_estocastico.append(melhor_fitness)

    np.savetxt("resultados_finais2.txt", melhores_fitness_estocastico, fmt='%d')
    print("Resultados do HC Estocástico salvos em 'resultados_finais2.txt'")
    print(f"Média (Estocástico): {np.mean(melhores_fitness_estocastico):.2f}")
    print(f"Desvio (Estocástico): {np.std(melhores_fitness_estocastico):.2f}")