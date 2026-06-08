import streamlit as st
import math
import numpy_financial as npf

st.set_page_config(page_title="Calculadora Matemática Financeira", page_icon="💰", layout="wide")

st.title("Calculadora de Matemática Financeira")
st.caption("Conversões, taxas, descontos, séries uniformes, VPL e TIR — com sequência HP12C.")

# ---------- helpers ----------
periodos_ano = {
    "ano comercial (360 dias)": 1,
    "semestre": 2,
    "trimestre": 4,
    "bimestre": 6,
    "mês": 12,
    "dia comercial": 360,
    "dia útil": 252,
}


def pct(x):
    return f"{x:.6f}%".replace(".", ",")


def money(x):
    return f"R$ {x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def taxa_decimal(taxa_percentual):
    return taxa_percentual / 100


def converter_taxa_proporcional(taxa, origem, destino):
    # taxa proporcional simples: divide/multiplica pela relação de períodos por ano
    fator = periodos_ano[destino] / periodos_ano[origem]
    return taxa * fator


def converter_taxa_equivalente(taxa, origem, destino):
    i = taxa_decimal(taxa)
    fator = periodos_ano[destino] / periodos_ano[origem]
    return ((1 + i) ** fator - 1) * 100


def pmt(rate, nper, pv, fv=0, when="end"):
    when_num = 1 if when == "begin" else 0
    return npf.pmt(rate, nper, pv, fv, when=when_num)


def fv(rate, nper, pmt_value, pv=0, when="end"):
    when_num = 1 if when == "begin" else 0
    return npf.fv(rate, nper, pmt_value, pv, when=when_num)


def pv(rate, nper, pmt_value=0, fv_value=0, when="end"):
    when_num = 1 if when == "begin" else 0
    return npf.pv(rate, nper, pmt_value, fv_value, when=when_num)

# ---------- sidebar ----------
st.sidebar.header("Menu")
opcao = st.sidebar.radio(
    "Escolha o cálculo",
    [
        "Conversão de taxas proporcionais",
        "Taxa equivalente",
        "Taxa nominal para efetiva",
        "Taxa real",
        "Desconto comercial simples (por fora)",
        "Desconto racional composto (por dentro)",
        "Série uniforme - calcular prestação (PMT)",
        "Série uniforme - calcular valor futuro (FV)",
        "Série uniforme - calcular valor presente (PV)",
        "VPL e TIR - fluxos irregulares",
        "Resumo HP12C",
    ],
)

st.sidebar.info("Use taxas em %, exemplo: 1,8 para 1,8%.")

# ---------- pages ----------
if opcao == "Conversão de taxas proporcionais":
    st.header("Conversão de taxas proporcionais")
    st.write("Use para juros simples/proporcionais. Regra: período maior para menor divide; menor para maior multiplica.")
    c1, c2, c3 = st.columns(3)
    taxa = c1.number_input("Taxa que tenho (%)", value=18.0, step=0.1)
    origem = c2.selectbox("Período da taxa que tenho", list(periodos_ano.keys()), index=0)
    destino = c3.selectbox("Período da taxa que quero", list(periodos_ano.keys()), index=4)
    res = converter_taxa_proporcional(taxa, origem, destino)
    st.success(f"Taxa proporcional: {pct(res)}")
    st.code(f"HP12C/manual: {taxa} × ({periodos_ano[destino]} ÷ {periodos_ano[origem]}) = {res:.6f}%")

elif opcao == "Taxa equivalente":
    st.header("Taxa equivalente")
    st.write("Use em juros compostos.")
    c1, c2, c3 = st.columns(3)
    taxa = c1.number_input("Taxa que tenho (%)", value=20.0, step=0.1)
    origem = c2.selectbox("Período da taxa que tenho", list(periodos_ano.keys()), index=4)
    destino = c3.selectbox("Período da taxa que quero", list(periodos_ano.keys()), index=3)
    res = converter_taxa_equivalente(taxa, origem, destino)
    fator = periodos_ano[destino] / periodos_ano[origem]
    st.success(f"Taxa equivalente: {pct(res)}")
    st.latex(r"i_q=(1+i_t)^n-1")
    st.code(f"Científica: (1 + {taxa/100}) ^ {fator} - 1 = {res/100:.6f}")

elif opcao == "Taxa nominal para efetiva":
    st.header("Taxa nominal para efetiva")
    st.write("Primeiro transforma a taxa nominal na unidade da capitalização; depois calcula a taxa efetiva no período desejado.")
    c1, c2, c3 = st.columns(3)
    taxa_nominal = c1.number_input("Taxa nominal (%)", value=18.0, step=0.1)
    periodo_nominal = c2.selectbox("Período nominal", list(periodos_ano.keys()), index=0)
    capitalizacao = c3.selectbox("Capitalização", list(periodos_ano.keys()), index=1)
    destino = st.selectbox("Quero taxa efetiva em", list(periodos_ano.keys()), index=0)
    taxa_cap = converter_taxa_proporcional(taxa_nominal, periodo_nominal, capitalizacao)
    efetiva = converter_taxa_equivalente(taxa_cap, capitalizacao, destino)
    st.success(f"Taxa efetiva: {pct(efetiva)}")
    st.write(f"Taxa na capitalização: {pct(taxa_cap)}")
    n = periodos_ano[destino] / periodos_ano[capitalizacao]
    st.code(f"HP12C:\n100 CHS PV\n{taxa_cap:.6f} i\n0 PMT\n{n:.6f} n\nFV\nResultado: {efetiva:.6f}%")

elif opcao == "Taxa real":
    st.header("Taxa real")
    c1, c2 = st.columns(2)
    taxa_efetiva = c1.number_input("Taxa efetiva / rendimento (%)", value=10.24, step=0.1)
    inflacao = c2.number_input("Inflação (%)", value=4.0, step=0.1)
    real = (((1 + taxa_decimal(taxa_efetiva)) / (1 + taxa_decimal(inflacao))) - 1) * 100
    st.success(f"Taxa real: {pct(real)}")
    st.latex(r"i_{real}=\frac{1+i_{efetiva}}{1+i_{inflação}}-1")
    st.code(f"({1+taxa_efetiva/100:.6f} ÷ {1+inflacao/100:.6f}) - 1 = {real/100:.6f}")

elif opcao == "Desconto comercial simples (por fora)":
    st.header("Desconto comercial simples / bancário / por fora")
    c1, c2, c3 = st.columns(3)
    vf = c1.number_input("VF / valor nominal", value=65000.0, step=100.0)
    d = c2.number_input("Taxa de desconto (%)", value=3.0, step=0.1)
    n = c3.number_input("Número de períodos", value=8.0, step=1.0)
    desconto = vf * taxa_decimal(d) * n
    pv_recebido = vf - desconto
    st.success(f"Desconto: {money(desconto)}")
    st.success(f"Valor recebido / PV: {money(pv_recebido)}")
    st.latex(r"D=VF\cdot d\cdot n")
    st.code(f"{vf} × {d/100} × {n} = {desconto:.2f}\nPV = VF - D = {pv_recebido:.2f}")

elif opcao == "Desconto racional composto (por dentro)":
    st.header("Desconto racional composto / por dentro")
    c1, c2, c3 = st.columns(3)
    vf = c1.number_input("FV / valor futuro", value=1000.0, step=100.0)
    i = c2.number_input("Taxa (%)", value=13.87, step=0.1)
    n = c3.number_input("Número de períodos", value=2.0, step=1.0)
    pv_calc = vf / ((1 + taxa_decimal(i)) ** n)
    desconto = vf - pv_calc
    st.success(f"PV / preço presente: {money(pv_calc)}")
    st.success(f"Desconto: {money(desconto)}")
    st.latex(r"PV=\frac{FV}{(1+i)^n}")
    st.code(f"HP12C:\n{vf} FV\n{i} i\n{n} n\nPV")

elif opcao == "Série uniforme - calcular prestação (PMT)":
    st.header("Série uniforme — calcular prestação PMT")
    c1, c2, c3 = st.columns(3)
    pv_val = c1.number_input("PV", value=36000.0, step=100.0)
    taxa = c2.number_input("Taxa por período (%)", value=1.8, step=0.1)
    n = c3.number_input("Número de parcelas", value=36, step=1)
    modo = st.radio("Tipo de série", ["postecipada (G END - primeira parcela depois)", "antecipada (G BEGIN - primeira parcela hoje)"], horizontal=True)
    when = "begin" if "BEGIN" in modo else "end"
    prest = pmt(taxa_decimal(taxa), int(n), pv_val, 0, when)
    st.success(f"PMT: {money(prest)}")
    st.code(f"HP12C:\nG {'BEGIN' if when == 'begin' else 'END'}\n{pv_val} PV\n{taxa} i\n{int(n)} n\nPMT")

elif opcao == "Série uniforme - calcular valor futuro (FV)":
    st.header("Série uniforme — calcular valor futuro FV")
    c1, c2, c3 = st.columns(3)
    pmt_val = c1.number_input("PMT / depósito", value=-1000.0, step=100.0)
    taxa = c2.number_input("Taxa por período (%)", value=1.0, step=0.1)
    n = c3.number_input("Número de períodos", value=360, step=1)
    modo = st.radio("Tipo de série", ["postecipada (G END)", "antecipada (G BEGIN)"], horizontal=True)
    when = "begin" if "BEGIN" in modo else "end"
    fv_calc = fv(taxa_decimal(taxa), int(n), pmt_val, 0, when)
    st.success(f"FV: {money(fv_calc)}")
    st.code(f"HP12C:\nG {'BEGIN' if when == 'begin' else 'END'}\n{abs(pmt_val)} CHS PMT\n{int(n)} n\n{taxa} i\nFV")

elif opcao == "Série uniforme - calcular valor presente (PV)":
    st.header("Série uniforme — calcular valor presente PV")
    c1, c2, c3 = st.columns(3)
    pmt_val = c1.number_input("PMT / parcela recebida", value=15000.0, step=100.0)
    taxa = c2.number_input("Taxa por período (%)", value=8.0, step=0.1)
    n = c3.number_input("Número de períodos", value=6, step=1)
    modo = st.radio("Tipo de série", ["postecipada (G END)", "antecipada (G BEGIN)"], horizontal=True)
    when = "begin" if "BEGIN" in modo else "end"
    pv_calc = pv(taxa_decimal(taxa), int(n), pmt_val, 0, when)
    st.success(f"PV: {money(pv_calc)}")
    st.code(f"HP12C:\nG {'BEGIN' if when == 'begin' else 'END'}\n{pmt_val} PMT\n{taxa} i\n{int(n)} n\nPV")

elif opcao == "VPL e TIR - fluxos irregulares":
    st.header("VPL e TIR — fluxos irregulares")
    st.write("Digite os fluxos separados por vírgula. O fluxo 0 normalmente é negativo.")
    fluxo_txt = st.text_area("Fluxos", value="-1200, 300, 400, 400, 500, 500, 500")
    taxa = st.number_input("Taxa mínima / taxa do banco (%)", value=20.0, step=0.1)
    try:
        fluxos = [float(x.strip().replace(".", "").replace(",", ".")) if x.strip().count(",") == 1 and "." in x.strip() else float(x.strip().replace(",", ".")) for x in fluxo_txt.replace(";", ",").split(",") if x.strip()]
        vpl = npf.npv(taxa_decimal(taxa), fluxos)
        tir = npf.irr(fluxos) * 100
        st.success(f"VPL / NPV: {money(vpl)}")
        st.success(f"TIR / IRR: {pct(tir)}")
        if vpl > 0 and tir > taxa:
            st.info("Conclusão: vale a pena, pois VPL > 0 e TIR > taxa.")
        elif vpl < 0 or tir < taxa:
            st.warning("Conclusão: não vale a pena, pois VPL < 0 ou TIR < taxa.")
        else:
            st.info("Conclusão: indiferente ou muito próximo do ponto de equilíbrio.")
        hp = ["f REG", f"{abs(fluxos[0])} {'CHS ' if fluxos[0] < 0 else ''}g CF0"]
        for f in fluxos[1:]:
            hp.append(f"{abs(f)} {'CHS ' if f < 0 else ''}g CFj")
        hp += [f"{taxa} i", "f NPV", "f IRR"]
        st.code("HP12C:\n" + "\n".join(hp))
    except Exception as e:
        st.error("Não consegui calcular. Confira se os fluxos estão separados por vírgula e se existe pelo menos uma entrada e uma saída.")

elif opcao == "Resumo HP12C":
    st.header("Resumo HP12C")
    st.markdown("""
### séries uniformes
**Postecipada:** `G END` — primeira parcela depois.  
**Antecipada:** `G BEGIN` — primeira parcela hoje, entrada, desde já ou à vista.

### sinais
**CHS** troca o sinal.  
Financiamento: recebe agora `PV +`, paga parcelas `PMT -`.  
Investimento: deposita `PMT -`, recebe no futuro `FV +`.

### VPL e TIR
`f REG` limpa os fluxos.  
Fluxo inicial: `valor CHS g CF0`.  
Fluxos seguintes: `valor g CFj`.  
Repetição: `quantidade g NJ`.  
Depois: `taxa i`, `f NPV`, `f IRR`.

### decisões
`VPL > 0` vale a pena.  
`VPL < 0` não vale.  
`TIR > i` vale a pena.  
`TIR < i` não vale.
""")

st.divider()
st.caption("Feito para estudar matemática financeira e conferir exercícios da HP12C.")
