"""
==========================================================================
DISCIPLINA : FEELT31405 - Eletromagnetismo (2026-2)
TRABALHO   : Trabalho 2 - Análise do Núcleo Magnético de um Transformador
             de Isolamento
DATA       : 08/12/2026
ALUNOS     : Arthur de Freitas Silva ........... Matricula: 12511EEL017
             Felipe Eduardo Oliveira Carvalho .. Matricula: 12421EEL013
             Vinicius Lima Garcia .............. Matricula: 12421EEL009

Dependências: numpy, matplotlib
COMO EXECUTAR: python T2_EM_ARTHUR_FELIPE_VINICIUS.py
==========================================================================
"""

import os # Para os Path dos gráficos gerados
import numpy as np # Para os calculos matemáticos

# Para a plotagem dos gráficos
import matplotlib
matplotlib.use("Agg")  # Salva PNG e nao bloqueia a execucao
import matplotlib.pyplot as plt


# CONSTANTES (parametros do trabalho)
MU_0 = 4 * np.pi * 1e-7      # Permeabilidade do espaço livre [H/m]
L_FE = 0.24                  # Comprimento médio do núcleo [m]
A = 3.00e-4                  # Área transversal [m^2]
I_ENSAIO = 0.40              # Corrente do ensaio [A]
TOLERANCIA_G = 0.15e-3       # Tolerância do entreferro [m]
N_INI = 200                  # Número inicial de espiras
G_INI = 0.10e-3              # Entreferro inicial [m]

L_MIN_R1 = 50.0e-3           # R1: indutância mínima [H]
FRAC_R2 = 0.80               # R2: fração máxima do limite de campo do material
TOL_NUM = 1e-9               # Tolerância numérica relativa para comparações (ponto flutuante)

MATERIAIS = {
    'Ferrite': {'mu_r': 2200, 'B_lim': 0.35},
    'Aço-Silício': {'mu_r': 1500, 'B_lim': 1.40},
    'Pó de Ferro': {'mu_r': 125, 'B_lim': 0.90}
}

L_ANOMALIA = 42.0e-3         # Indutância medida na anomalia [H]

PASTA = os.path.dirname(os.path.abspath(__file__))
LINHA = "=" * 78             # Separador dos títulos de cada passo


# FUNÇÕES DO MODELO

# 3(a)
def calcula_relutancias(mu_r, g):
    """
    Calcula as relutâncias parciais e total do circuito magnético.

    Parametros:
      mu_r (float): permeabilidade relativa do material.
      g (float): comprimento do entreferro [m].
    Retorna: Relutância do núcleo, do entreferro e total [A.e/Wb].
    """
    R_fe = L_FE / (mu_r * MU_0 * A)
    R_g = g / (MU_0 * A)
    R_tot = R_fe + R_g
    return R_fe, R_g, R_tot


def calcula_B(N, I, R_tot):
    """
    Calcula o fluxo e a densidade de fluxo magnético B.

    Parametros:
      N (int): número de espiras.
      I (float): corrente [A].
      R_tot (float): relutância total [A.e/Wb].
    Retorna: B [T] e fluxo [Wb].
    """
    fluxo = (N * I) / R_tot
    B = fluxo / A
    return B, fluxo


# 3(b)
def calcula_grandezas(N, I, mu_r, g):
    """
    Calcula as grandezas magnéticas (H, fluxo, indutância e energias).

    Parametros:
      N (int): número de espiras.
      I (float): corrente [A].
      mu_r (float): permeabilidade relativa do material.
      g (float): comprimento do entreferro [m].
    Retorna: Dicionário com todas as grandezas calculadas.
    """
    R_fe, R_g, R_tot = calcula_relutancias(mu_r, g)
    B, fluxo = calcula_B(N, I, R_tot)

    H_fe = B / (mu_r * MU_0)
    H_g = B / MU_0 if g > 0 else 0.0

    L = N * fluxo / I                      # L = N*Phi/I (definição)
    W = 0.5 * L * (I**2)
    W_fe = 0.5 * (fluxo**2) * R_fe
    W_g = 0.5 * (fluxo**2) * R_g

    # Densidades de energia [J/m^3] e volumes [m^3]
    w_fe = 0.5 * B * H_fe
    w_g = 0.5 * B * H_g if g > 0 else 0.0
    V_fe = A * L_FE
    V_g = A * g

    return {
        'B': B, 'fluxo': fluxo, 'H_fe': H_fe, 'H_g': H_g,
        'L': L, 'W': W, 'W_fe': W_fe, 'W_g': W_g,
        'w_fe': w_fe, 'w_g': w_g, 'V_fe': V_fe, 'V_g': V_g,
        'W_fe_vol': w_fe * V_fe, 'W_g_vol': w_g * V_g,
        'frac_g': W_g / W,
        'R_fe': R_fe, 'R_g': R_g, 'R_tot': R_tot
    }


def folga_para_L(mu_r, N, L):
    """Folga g [m] que produz a indutância L [H] (mu_r constante): g = mu0*A*N^2/L - lfe/mu_r."""
    return MU_0 * A * N**2 / L - L_FE / mu_r


def folga_para_B(mu_r, N, I, B):
    """Folga g [m] que produz a densidade B [T]: g = mu0*N*I/B - lfe/mu_r."""
    return MU_0 * N * I / B - L_FE / mu_r


# 3(c)
def verifica_limites(L, B, limite_B):
    """
    Verifica R1, R2 e a validade do modelo linear.

    Parametros:
      L (float): Indutância calculada [H].
      B (float): Densidade de fluxo magnético calculada [T].
      limite_B (float): Limite de campo do material [T].
    Retorna: Tupla de booleanos (Atende R1: L >= 50 mH,
             Atende R2: B <= 80% do limite,
             Modelo linear válido: B <= limite do material).
    """
    R1 = L >= L_MIN_R1 * (1 - TOL_NUM)
    R2 = B <= FRAC_R2 * limite_B * (1 + TOL_NUM)
    valido = B <= limite_B * (1 + TOL_NUM)
    return R1, R2, valido


# GRÁFICOS G1 a G3

def plotar_G1():
    # Inicialização dos valores
    mu = MATERIAIS['Ferrite']['mu_r']
    lim = MATERIAIS['Ferrite']['B_lim']
    g_vetor = np.linspace(0.05e-3, 0.40e-3, 200)
    L_g1, B_g1 = np.zeros(200), np.zeros(200)

    for i, g in enumerate(g_vetor):
        res = calcula_grandezas(N_INI, I_ENSAIO, mu, g)
        L_g1[i] = res['L'] * 1000  # H -> mH
        B_g1[i] = res['B']
    r_nom = calcula_grandezas(N_INI, I_ENSAIO, mu, G_INI)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Painel 1: Indutância
    ax1.plot(g_vetor*1000, L_g1, "b-", linewidth=2, label="Indutância L")
    ax1.axvline(G_INI*1000, color="gray", linestyle="--", label="g nominal (0.10 mm)")
    ax1.plot([G_INI*1000], [r_nom['L']*1000], "ko")
    ax1.axhline(50, color="red", linestyle=":", linewidth=2, label="Limite R1 (50 mH)")

    ax1.set_title("Indutância × Entreferro")
    ax1.set_xlabel("Entreferro g (mm)")
    ax1.set_ylabel("Indutância L (mH)")
    ax1.grid(True, linestyle=":", alpha=0.7)
    ax1.legend()

    # Painel 2: Densidade de Fluxo
    ax2.plot(g_vetor*1000, B_g1, "g-", linewidth=2, label="Densidade de fluxo B")
    ax2.axvline(G_INI*1000, color="gray", linestyle="--", label="g nominal (0.10 mm)")
    ax2.plot([G_INI*1000], [r_nom['B']], "ko")
    ax2.axhline(FRAC_R2 * lim, color="red", linestyle=":", linewidth=2, label="Limite R2 (0.28 T = 80% de 0.35 T)")
    ax2.axhline(lim, color="black", linestyle="-.", label="Limite de validade linear (0.35 T)")

    ax2.set_title("Densidade de Fluxo × Entreferro")
    ax2.set_xlabel("Entreferro g (mm)")
    ax2.set_ylabel("Densidade de fluxo B (T)")
    ax2.grid(True, linestyle=":", alpha=0.7)
    ax2.legend()

    plt.suptitle("G1 – Configuração Inicial (Ferrite, N=200, I=0.40 A)", fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA, "G1_config_inicial.png"), dpi=200)
    plt.close()


def plotar_G2():
    g_nom_vetor = np.array([round(0.05 * k, 2) * 1e-3 for k in range(1, 6)])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    cores = ["blue", "orange", "green"]

    for idx, (mat, props) in enumerate(MATERIAIS.items()):
        L_tol_list = np.zeros(len(g_nom_vetor))
        B_nom_list = np.zeros(len(g_nom_vetor))

        for i, g_nom in enumerate(g_nom_vetor):
            res_nom = calcula_grandezas(220, I_ENSAIO, props['mu_r'], g_nom)
            res_tol = calcula_grandezas(220, I_ENSAIO, props['mu_r'], g_nom + TOLERANCIA_G)
            L_tol_list[i] = res_tol['L'] * 1000
            B_nom_list[i] = res_nom['B']

        ax1.plot(g_nom_vetor*1000, L_tol_list, marker="o", color=cores[idx], linewidth=2, label=mat)
        ax2.plot(g_nom_vetor*1000, B_nom_list, marker="o", color=cores[idx], linewidth=2, label=mat)
        lim_r2 = FRAC_R2 * props['B_lim']
        ax2.axhline(lim_r2, color=cores[idx], linestyle=":", alpha=0.8,
                    label=f"R2 {mat} ({lim_r2:.2f} T)")

    ax1.axhline(50, color="red", linestyle="--", linewidth=2, label="Limite R1 (50 mH)")

    ax1.set_title("R1 – Indutância com tolerância")
    ax1.set_xlabel("Entreferro nominal g_nom (mm)")
    ax1.set_ylabel("Indutância L na folga com tolerância (mH)")
    ax1.grid(True, linestyle=":", alpha=0.7)
    ax1.legend()

    ax2.set_title("R2 – Densidade de fluxo na folga nominal")
    ax2.set_xlabel("Entreferro nominal g_nom (mm)")
    ax2.set_ylabel("Densidade de fluxo B nominal (T)")
    ax2.grid(True, linestyle=":", alpha=0.7)
    ax2.legend(fontsize=8)

    plt.suptitle("G2 – Varredura para N=220 (I=0.40 A)", fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA, "G2_varredura_N220.png"), dpi=200)
    plt.close()


def plotar_G3(N_fin, mat_fin, g_fin):
    g_vetor = np.linspace(0.05e-3, 0.40e-3, 200)
    mu_r_fin = MATERIAIS[mat_fin]['mu_r']
    lim_ini = MATERIAIS['Ferrite']['B_lim']
    lim_fin = MATERIAIS[mat_fin]['B_lim']

    L_g1, B_g1 = np.zeros(200), np.zeros(200)
    L_g3, B_g3 = np.zeros(200), np.zeros(200)

    for i, g in enumerate(g_vetor):
        res_ini = calcula_grandezas(N_INI, I_ENSAIO, MATERIAIS['Ferrite']['mu_r'], g)
        L_g1[i] = res_ini['L'] * 1000
        B_g1[i] = res_ini['B']

        res_fin = calcula_grandezas(N_fin, I_ENSAIO, mu_r_fin, g)
        L_g3[i] = res_fin['L'] * 1000
        B_g3[i] = res_fin['B']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    ax1.plot(g_vetor*1000, L_g1, "b--", linewidth=2, label="Inicial (Ferrite, N=200)")
    ax1.plot(g_vetor*1000, L_g3, "g-", linewidth=2, label=f"Final ({mat_fin}, N={N_fin})")
    ax1.axhline(50, color="red", linestyle=":", linewidth=2, label="R1 (50 mH)")
    ax1.axvline(g_fin*1000, color="green", linestyle=":", alpha=0.6,
                label=f"g_nom final ({g_fin*1000:.2f} mm)")
    ax1.axvline((g_fin + TOLERANCIA_G)*1000, color="green", linestyle="-.", alpha=0.6,
                label=f"g_nom final + tol. ({(g_fin+TOLERANCIA_G)*1000:.2f} mm)")
    ax1.axvline(G_INI*1000, color="blue", linestyle=":", alpha=0.6, label="g nominal inicial (0.10 mm)")

    ax1.set_title("Comparação de Indutância")
    ax1.set_xlabel("Entreferro g (mm)")
    ax1.set_ylabel("Indutância L (mH)")
    ax1.grid(True, linestyle=":", alpha=0.7)
    ax1.legend(fontsize=8)

    ax2.plot(g_vetor*1000, B_g1, "b--", linewidth=2, label="Inicial (Ferrite, N=200)")
    ax2.plot(g_vetor*1000, B_g3, "g-", linewidth=2, label=f"Final ({mat_fin}, N={N_fin})")
    ax2.axhline(FRAC_R2 * lim_ini, color="blue", linestyle=":", alpha=0.7,
                label=f"R2 inicial ({FRAC_R2*lim_ini:.2f} T)")
    ax2.axhline(lim_ini, color="blue", linestyle="-.", alpha=0.5,
                label=f"Validade linear inicial ({lim_ini:.2f} T)")
    ax2.axhline(FRAC_R2 * lim_fin, color="green", linestyle=":", alpha=0.7,
                label=f"R2 final ({FRAC_R2*lim_fin:.2f} T)")
    ax2.axhline(lim_fin, color="green", linestyle="-.", alpha=0.5,
                label=f"Validade linear final ({lim_fin:.2f} T)")
    ax2.axvline(g_fin*1000, color="green", linestyle=":", alpha=0.6)
    ax2.axvline((g_fin + TOLERANCIA_G)*1000, color="green", linestyle="-.", alpha=0.6)
    ax2.axvline(G_INI*1000, color="blue", linestyle=":", alpha=0.6)

    ax2.set_title("Comparação de Densidade de Fluxo")
    ax2.set_xlabel("Entreferro g (mm)")
    ax2.set_ylabel("Densidade de fluxo B (T)")
    ax2.grid(True, linestyle=":", alpha=0.7)
    ax2.legend(fontsize=8)

    plt.suptitle("G3 – Comparação entre Configuração Inicial e Final", fontsize=16, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PASTA, "G3_comparacao_final.png"), dpi=200)
    plt.close()


# EXECUÇÃO

if __name__ == "__main__":

    mu_fe = MATERIAIS['Ferrite']['mu_r']
    B_lim_fe = MATERIAIS['Ferrite']['B_lim']
    g_tol = G_INI + TOLERANCIA_G
    r_nom = calcula_grandezas(N_INI, I_ENSAIO, mu_fe, G_INI)      # inicial, folga nominal
    r_tol = calcula_grandezas(N_INI, I_ENSAIO, mu_fe, g_tol)      # inicial, folga com tolerância

    print(LINHA)
    print("PASSOS 1 e 2 - Modelagem física e previsões: resolvidos à mão (ver relatório)")
    print(LINHA)

    # ------------------------------------------------------------------
    # PASSO 3 - Implementação e validação
    # ------------------------------------------------------------------
    print("\n" + LINHA)
    print("PASSO 3 - Implementação e validação")
    print(LINHA)
    print("Exemplo das funções: Ferrite, N = 200, g = 0.10 mm")
    print(f"Passo 3 (a): R_fe = {r_nom['R_fe']:.4e} ; R_g = {r_nom['R_g']:.4e} ; "
          f"R_tot = {r_nom['R_tot']:.4e} A.e/Wb ; B = {r_nom['B']:.4f} T")
    print(f"Passo 3 (b): Phi = {r_nom['fluxo']:.4e} Wb ; L = {r_nom['L']*1000:.2f} mH ; "
          f"W = {r_nom['W']:.4e} J ; W_fe = {r_nom['W_fe']:.4e} J ; W_g = {r_nom['W_g']:.4e} J")
    R1, R2, valido = verifica_limites(r_nom['L'], r_nom['B'], B_lim_fe)
    print(f"Passo 3 (c): R1 = {'ATENDE' if R1 else 'NÃO ATENDE'} ; R2 = {'ATENDE' if R2 else 'NÃO ATENDE'} ; "
          f"modelo linear = {'VÁLIDO' if valido else 'INVÁLIDO'}")

    # Validação: aço-silício, N = 200 (g = 0 e g = 0.10 mm)
    v0 = calcula_grandezas(200, I_ENSAIO, 1500, 0.0)
    v1 = calcula_grandezas(200, I_ENSAIO, 1500, G_INI)
    B_ref = MU_0 * 1500 * 200 * I_ENSAIO / L_FE            # B analítico para g = 0
    ampere = v1['H_fe'] * L_FE + v1['H_g'] * G_INI         # deve ser igual a N*I
    W_soma = v1['W_fe'] + v1['W_g']                        # deve ser igual a W
    testes = [
        ("B com g=0 vs mu0*mur*N*I/lfe [T]", v0['B'], B_ref),
        ("Hfe*lfe + Hg*g vs N*I [A]", ampere, 200 * I_ENSAIO),
        ("W vs Wfe + Wg [J]", v1['W'], W_soma),
    ]
    print("\nPasso 3 (validação):")
    print(f"  {'Teste':<36}{'Calculado':>13}{'Referência':>13}{'Resíduo':>12}{'Erro rel.':>12}")
    erro_max = 0
    for nome, calc, ref in testes:
        erro_rel = abs(calc - ref) / abs(ref)
        erro_max = max(erro_max, erro_rel)
        print(f"  {nome:<36}{calc:>13.6e}{ref:>13.6e}{abs(calc-ref):>12.2e}{erro_rel:>12.2e}")
    print("  Resultado:", "APROVADA (erro relativo < 1e-9)" if erro_max < TOL_NUM else "REPROVADA")

    # ------------------------------------------------------------------
    # PASSO 4 - Análise da configuração inicial (Ferrite, N = 200)
    # ------------------------------------------------------------------
    print("\n" + LINHA)
    print("PASSO 4 - Análise da configuração inicial (Ferrite, N = 200, I = 0.40 A)")
    print(LINHA)
    print(f"Passo 4 (a) e (c):  {'Grandeza':<18}{'(a) g = 0.10 mm':>18}{'(c) g = 0.25 mm':>18}")
    tabela = [  # rótulo, chave, fator de escala, formato
        ("B [T]", 'B', 1, ".4f"),
        ("H_fe [A/m]", 'H_fe', 1, ".2f"),
        ("H_g [A/m]", 'H_g', 1, ".2f"),
        ("Phi [Wb]", 'fluxo', 1, ".4e"),
        ("L [mH]", 'L', 1000, ".2f"),
        ("W [J]", 'W', 1, ".4e"),
        ("W_fe [J]", 'W_fe', 1, ".4e"),
        ("W_g [J]", 'W_g', 1, ".4e"),
        ("w_fe [J/m3]", 'w_fe', 1, ".2f"),
        ("w_g [J/m3]", 'w_g', 1, ".2f"),
        ("Energia no ar [%]", 'frac_g', 100, ".2f"),
    ]
    for rotulo, chave, k, f in tabela:
        print(f"                    {rotulo:<18}{r_nom[chave]*k:>18{f}}{r_tol[chave]*k:>18{f}}")
    print(f"Passo 4 (a) verificação com volumes (V_fe = {r_nom['V_fe']:.2e} m3 ; V_g = {r_nom['V_g']:.2e} m3):")
    print(f"  w_fe*V_fe = {r_nom['W_fe_vol']:.4e} J (W_fe = {r_nom['W_fe']:.4e} J) ; "
          f"w_g*V_g = {r_nom['W_g_vol']:.4e} J (W_g = {r_nom['W_g']:.4e} J)")

    g_R1 = folga_para_L(mu_fe, N_INI, L_MIN_R1)
    g_R2 = folga_para_B(mu_fe, N_INI, I_ENSAIO, FRAC_R2 * B_lim_fe)
    g_lin = folga_para_B(mu_fe, N_INI, I_ENSAIO, B_lim_fe)
    print("Passo 4 (b): limites em função de g (ver gráfico G1)")
    print(f"  R1 (L >= 50 mH)        -> g <= {g_R1*1000:.4f} mm")
    print(f"  R2 (B <= {FRAC_R2*B_lim_fe:.2f} T)       -> g >= {g_R2*1000:.4f} mm")
    print(f"  Validade linear (B <= {B_lim_fe:.2f} T) -> g >= {g_lin*1000:.4f} mm")
    print("  Nenhum g atende R1 e R2 simultaneamente para a ferrite com N = 200.")

    print("Passo 4 (c): de g = 0.10 mm para g = 0.25 mm")
    print(f"  L: {r_nom['L']*1000:.2f} -> {r_tol['L']*1000:.2f} mH ({(r_tol['L']/r_nom['L']-1)*100:.2f} %) ; "
          f"B: {r_nom['B']:.4f} -> {r_tol['B']:.4f} T ({(r_tol['B']/r_nom['B']-1)*100:.2f} %)")
    print(f"  W_fe: {r_nom['W_fe']:.3e} -> {r_tol['W_fe']:.3e} J ; W_g: {r_nom['W_g']:.3e} -> {r_tol['W_g']:.3e} J ; "
          f"energia no ar: {r_nom['frac_g']*100:.2f} % -> {r_tol['frac_g']*100:.2f} %")
    print("  Com g maior o fluxo cai e a energia do núcleo (~Phi^2) diminui mais; o ar passa a concentrar a energia.")

    print(f"Passo 4 (d): validade do modelo linear (B <= {B_lim_fe:.2f} T)")
    for nome, r in (("g = 0.10 mm", r_nom), ("g = 0.25 mm", r_tol)):
        R1, R2, valido = verifica_limites(r['L'], r['B'], B_lim_fe)
        print(f"  {nome}: B = {r['B']:.4f} T -> {'VÁLIDO' if valido else 'FORA DA VALIDADE (B, H, Phi, L, W e energias não valem)'}"
              f" | R1: {'ok' if R1 else 'não'} | R2: {'ok' if R2 else 'não'}")
    print("  Valores fora da validade são extrapolações: o material real satura e mu_r cai.")

    # ------------------------------------------------------------------
    # PASSO 5 - Anomalia na montagem (L medida = 42.0 mH)
    # ------------------------------------------------------------------
    print("\n" + LINHA)
    print("PASSO 5 - Investigação de uma anomalia na montagem")
    print(LINHA)
    g_eq = folga_para_L(mu_fe, N_INI, L_ANOMALIA)
    r_eq = calcula_grandezas(N_INI, I_ENSAIO, mu_fe, g_eq)
    print("Passo 5 (a): g = mu0*A*N^2/L - lfe/mu_r")
    print(f"Passo 5 (b): g_eq = {g_eq*1000:.4f} mm | nominal = {G_INI*1000:.2f} mm | "
          f"nominal + tolerância = {g_tol*1000:.2f} mm")
    print(f"  Acréscimo estimado = {(g_eq-G_INI)*1000:.4f} mm ({(g_eq-G_INI)/TOLERANCIA_G*100:.2f} % da tolerância de 0.15 mm)")
    print(f"Passo 5 (c): {'Grandeza':<26}{'Nominal':>14}{'Folga estimada':>16}")
    print(f"             {'g [mm]':<26}{G_INI*1000:>14.4f}{g_eq*1000:>16.4f}")
    print(f"             {'L [mH]':<26}{r_nom['L']*1000:>14.2f}{r_eq['L']*1000:>16.2f}")
    print(f"             {'B [T]':<26}{r_nom['B']:>14.4f}{r_eq['B']:>16.4f}")
    print(f"             {'W_fe [J]':<26}{r_nom['W_fe']:>14.4e}{r_eq['W_fe']:>16.4e}")
    print(f"             {'W_g [J]':<26}{r_nom['W_g']:>14.4e}{r_eq['W_g']:>16.4e}")
    print(f"             {'W total [J]':<26}{r_nom['W']:>14.4e}{r_eq['W']:>16.4e}")
    print(f"             {'Energia no entreferro [%]':<26}{r_nom['frac_g']*100:>14.2f}{r_eq['frac_g']*100:>16.2f}")
    for nome, r in (("Nominal", r_nom), ("Folga estimada", r_eq)):
        R1, R2, valido = verifica_limites(r['L'], r['B'], B_lim_fe)
        print(f"  {nome}: {'VÁLIDO' if valido else 'FORA DA VALIDADE LINEAR'} (B = {r['B']:.4f} T, limite {B_lim_fe:.2f} T)")
    print("Passo 5 (d): L isolada não prova a folga: depende também de mu_r (polarização, temperatura),")
    print("  N e área efetiva. Outras causas: mu_r menor que o nominal / início de saturação; espiras em curto;")
    print("  erro de medição. Dado adicional: medida direta da folga ou L em várias correntes de polarização.")

    # ------------------------------------------------------------------
    # PASSO 6 - Decisão de projeto
    # ------------------------------------------------------------------
    print("\n" + LINHA)
    print("PASSO 6 - Decisão de projeto: material e enrolamento")
    print(LINHA)
    print("Passo 6 (a): configuração inicial (Ferrite, N = 200)")
    for nome, r in (("g = 0.10 mm", r_nom), ("g = 0.25 mm", r_tol)):
        R1, R2, valido = verifica_limites(r['L'], r['B'], B_lim_fe)
        print(f"  {nome}: L = {r['L']*1000:.2f} mH (R1 {'ok' if R1 else 'FALHA'}) ; "
              f"B = {r['B']:.4f} T (R2 {'ok' if R2 else 'FALHA'})")
    print("  Não atende R1 e R2 nas duas condições ao mesmo tempo.")

    # (b) varredura simples com laços
    gs = [round(0.05 * k, 2) * 1e-3 for k in range(1, 6)]       # 0.05 ... 0.25 mm
    validas = []
    print("\nPasso 6 (b): configurações que atendem R1 e R2 (nominal e com tolerância)")
    print(f"  {'Material':<12}{'N':>5}{'g_nom[mm]':>11}{'L_nom[mH]':>11}{'B_nom[T]':>10}{'L_tol[mH]':>11}{'B_tol[T]':>10}")
    for mat, props in MATERIAIS.items():
        achou = False
        for n in range(120, 261, 20):
            for g_nom in gs:
                r_n = calcula_grandezas(n, I_ENSAIO, props['mu_r'], g_nom)
                r_t = calcula_grandezas(n, I_ENSAIO, props['mu_r'], g_nom + TOLERANCIA_G)
                R1n, R2n, val_n = verifica_limites(r_n['L'], r_n['B'], props['B_lim'])
                R1t, R2t, val_t = verifica_limites(r_t['L'], r_t['B'], props['B_lim'])
                if R1n and R2n and val_n and R1t and R2t and val_t:
                    achou = True
                    # margem mínima: R1 na tolerância e R2 no nominal (usada só em caso de empate)
                    margem = min(r_t['L'] / L_MIN_R1 - 1, 1 - r_n['B'] / (FRAC_R2 * props['B_lim']))
                    validas.append({'mat': mat, 'N': n, 'g_nom': g_nom, 'margem': margem,
                                    'rn': r_n, 'rt': r_t})
                    print(f"  {mat:<12}{n:>5}{g_nom*1000:>11.2f}{r_n['L']*1000:>11.2f}{r_n['B']:>10.4f}"
                          f"{r_t['L']*1000:>11.2f}{r_t['B']:>10.4f}")
        if not achou:
            print(f"  {mat:<12} nenhuma configuração válida")

    conf = None
    if validas:
        # (c) menor N; em caso de empate, maior margem mínima de projeto
        n_min = min(c['N'] for c in validas)
        candidatas = sorted([c for c in validas if c['N'] == n_min], key=lambda c: c['margem'], reverse=True)
        conf = candidatas[0]
        rn, rt = conf['rn'], conf['rt']
        print(f"\nPasso 6 (c): configuração escolhida = {conf['mat']}, N = {conf['N']}, "
              f"g_nom = {conf['g_nom']*1000:.2f} mm")
        print(f"  Critério: menor N entre as válidas ({n_min}); "
              + ("empate resolvido pela maior margem mínima." if len(candidatas) > 1
                 else "sem empate (única combinação com esse N)."))
        print(f"  {'':<8}{'L [mH]':>10}{'B [T]':>10}{'W [J]':>14}")
        print(f"  {'Nominal':<8}{rn['L']*1000:>10.2f}{rn['B']:>10.4f}{rn['W']:>14.4e}")
        print(f"  {'Tol.':<8}{rt['L']*1000:>10.2f}{rt['B']:>10.4f}{rt['W']:>14.4e}")
        dif = conf['N'] - N_INI
        print(f"  Espiras: {'acrescentadas' if dif > 0 else 'poupadas'} {abs(dif)} em relação a N = 200")

        # (d)
        print("\nPasso 6 (d): inicial x final (ver gráfico G3)")
        print(f"  {'Configuração':<28}{'L_nom[mH]':>11}{'L_tol[mH]':>11}{'B_nom[T]':>10}{'B_tol[T]':>10}")
        print(f"  {'Inicial (Ferrite, N=200)':<28}{r_nom['L']*1000:>11.2f}{r_tol['L']*1000:>11.2f}"
              f"{r_nom['B']:>10.4f}{r_tol['B']:>10.4f}")
        print(f"  {'Final (' + conf['mat'] + ', N=' + str(conf['N']) + ')':<28}{rn['L']*1000:>11.2f}{rt['L']*1000:>11.2f}"
              f"{rn['B']:>10.4f}{rt['B']:>10.4f}")
        print("  Limitações em CA: perdas (histerese e correntes parasitas) e mu_r variável com B e frequência;")
        print("  a corrente real de magnetização não é a DC de 0.40 A; dispersão e espraiamento alteram L e B.")
    else:
        print("Passo 6 (c): nenhuma configuração válida encontrada.")

    # ------------------------------------------------------------------
    # PASSO 2 - Confronto das previsões
    # ------------------------------------------------------------------
    r_n240 = calcula_grandezas(240, I_ENSAIO, mu_fe, G_INI)
    print("\n" + LINHA)
    print("PASSO 2 - Confronto das previsões com os resultados")
    print(LINHA)
    print(f"(a) g de 0.10 para 0.25 mm: Phi e L caem {(1-r_tol['L']/r_nom['L'])*100:.2f} %")
    print(f"(b) N de 200 para 240 (I fixo): B x{r_n240['B']/r_nom['B']:.2f} (~N) ; L x{r_n240['L']/r_nom['L']:.2f} (~N^2)")
    print("(c) Maior mu_r (ferrite) não garantiu configuração válida: o limite de B da ferrite é baixo."
          + (f" Final: {conf['mat']} (mu_r = {MATERIAIS[conf['mat']]['mu_r']})." if conf else ""))

    # ------------------------------------------------------------------
    # GRÁFICOS
    # ------------------------------------------------------------------
    print("\n" + LINHA)
    plotar_G1()
    plotar_G2()
    if conf is not None:
        plotar_G3(conf['N'], conf['mat'], conf['g_nom'])
    print("Gráficos G1, G2 e G3 salvos em:", PASTA)
    print("Execução concluída.")
