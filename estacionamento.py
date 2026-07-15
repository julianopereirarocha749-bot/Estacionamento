import pickle
import os
from datetime import datetime

ARQUIVO = "dados_estacionamento.pkl"
TOLERANCIA_MINUTOS = 15

PRECOS = {
    "CARRO": {"DIA": 5.00, "NOITE": 8.00},
    "MOTO": {"DIA": 3.00, "NOITE": 5.00}
}

vagas = []
for i in range(1, 11):
    vagas.append({"numero": i, "tipo": "comum", "status": "livre"})

mensalistas = []
tickets = []

def salvar_dados():
    
    try:
        with open(ARQUIVO, 'wb') as f:
            pickle.dump({"vagas": vagas, "mensalistas": mensalistas, "tickets": tickets}, f)
    except:
        print("Erro ao salvar o arquivo.")

def carregar_dados():
    
    global vagas, mensalistas, tickets
    if os.path.exists(ARQUIVO):
        try:
            with open(ARQUIVO, 'rb') as f:
                dados = pickle.load(f)
                vagas = dados["vagas"]
                mensalistas = dados["mensalistas"]
                tickets = dados["tickets"]
        except:
            print("Erro ao ler o arquivo. Comecando do zero.")

def registrar_entrada():
    print("\n--- REGISTRAR ENTRADA ---")
    placa = input("Placa do veiculo: ").strip().upper()
    
    if placa == "":
        print("A placa nao pode ser vazia.")
        return

    
    for cliente in mensalistas:
        if cliente["placa"] == placa:
            if cliente["status"] == "Em dia":
                print(f"Mensalista {cliente['nome']} liberado. Sem cobranca de horas.")
                return
            else:
                print("Mensalidade atrasada. Tratando como cliente avulso.")
                break

    tipo_veiculo = input("Carro ou Moto (C/M)? ").strip().upper()
    if tipo_veiculo == 'M':
        veiculo = "MOTO"
    else:
        veiculo = "CARRO"
    
    turno_input = input("Turno Diurno ou Noturno (D/N)? ").strip().upper()
    if turno_input == 'N':
        turno = "NOITE"
    else:
        turno = "DIA"


    vaga_livre = None
    for v in vagas:
        if v["status"] == "livre":
            vaga_livre = v
            break
            
    if vaga_livre != None:
        vaga_livre["status"] = "ocupada"
        hora_entrada = datetime.now()
        
        ticket = {
            "placa": placa,
            "vaga_numero": vaga_livre["numero"],
            "veiculo": veiculo,
            "turno": turno,
            "entrada": hora_entrada,
            "saida": None,
            "valor_pago": 0.0,
            "status": "Aberto"
        }
        tickets.append(ticket)
        salvar_dados()
        print(f"Entrada registrada. Va para a vaga {vaga_livre['numero']}.")
        print(f"Hora: {hora_entrada.strftime('%H:%M:%S')}")
    else:
        print("Estacionamento lotado.")

def registrar_saida():
    print("\n--- REGISTRAR SAIDA ---")
    placa = input("Placa do veiculo: ").strip().upper()
    
    
    ticket_atual = None
    for t in tickets:
        if t["placa"] == placa and t["status"] == "Aberto":
            ticket_atual = t
            break
            
    if ticket_atual == None:
        print("Veiculo nao encontrado no patio.")
        return
        
    hora_saida = datetime.now()
    ticket_atual["saida"] = hora_saida
    ticket_atual["status"] = "Fechado"
    
    
    for v in vagas:
        if v["numero"] == ticket_atual["vaga_numero"]:
            v["status"] = "livre"
            break
            
    
    tempo = hora_saida - ticket_atual["entrada"]
    minutos = int(tempo.total_seconds() / 60)
    
    print(f"Tempo de permanencia: {minutos} minutos.")
    
    if minutos <= TOLERANCIA_MINUTOS:
        print("Tempo de cortesia. Valor a pagar: R$ 0.00")
    else:
        
        horas = minutos // 60
        if minutos % 60 > 0:
            horas = horas + 1
            
        valor_hora = PRECOS[ticket_atual["veiculo"]][ticket_atual["turno"]]
        total = horas * valor_hora
        ticket_atual["valor_pago"] = total
        
        print(f"Preco da hora: R$ {valor_hora:.2f}")
        print(f"Total a pagar: R$ {total:.2f}")
        
    salvar_dados()

def gerenciar_mensalistas():
    while True:
        print("\n--- MENU MENSALISTAS ---")
        print("1. Cadastrar cliente")
        print("2. Listar clientes")
        print("3. Atualizar status")
        print("4. Excluir cliente")
        print("0. Voltar")
        
        opcao = input("Escolha: ")
        
        if opcao == '1':
            nome = input("Nome: ")
            placa = input("Placa: ").strip().upper()
            if nome != "" and placa != "":
                mensalistas.append({"nome": nome, "placa": placa, "status": "Em dia"})
                salvar_dados()
                print("Cliente cadastrado.")
            else:
                print("Nome ou placa invalidos.")
                
        elif opcao == '2':
            if len(mensalistas) == 0:
                print("Nenhum cliente cadastrado.")
            else:
                for i in range(len(mensalistas)):
                    c = mensalistas[i]
                    print(f"ID {i} - Nome: {c['nome']} | Placa: {c['placa']} | Status: {c['status']}")
                    
        elif opcao == '3':
            try:
                id_cliente = int(input("Digite o ID do cliente: "))
                if id_cliente >= 0 and id_cliente < len(mensalistas):
                    novo_status = input("Novo status: ")
                    mensalistas[id_cliente]["status"] = novo_status
                    salvar_dados()
                    print("Status atualizado.")
                else:
                    print("ID invalido.")
            except:
                print("Digite apenas numeros.")
                
        elif opcao == '4':
            try:
                id_cliente = int(input("Digite o ID do cliente: "))
                if id_cliente >= 0 and id_cliente < len(mensalistas):
                    mensalistas.pop(id_cliente)
                    salvar_dados()
                    print("Cliente excluido.")
                else:
                    print("ID invalido.")
            except:
                print("Digite apenas numeros.")
                
        elif opcao == '0':
            break
        else:
            print("Opcao invalida.")

def gerar_relatorios():
    while True:
        print("\n--- RELATORIOS ---")
        print("1. Vagas ocupadas")
        print("2. Faturamento total")
        print("0. Voltar")
        
        opcao = input("Escolha: ")
        
        if opcao == '1':
            contagem = 0
            for v in vagas:
                if v["status"] == "ocupada":
                    contagem = contagem + 1
                    print(f"Vaga {v['numero']} - Ocupada")
            print(f"Total de vagas ocupadas: {contagem}")
                
        elif opcao == '2':
            total = 0
            for t in tickets:
                if t["status"] == "Fechado":
                    total = total + t["valor_pago"]
            print(f"Faturamento do dia: R$ {total:.2f}")
            
        elif opcao == '0':
            break
        else:
            print("Opcao invalida.")

def menu_principal():
    carregar_dados()
    
    while True:
        print("\n===============================")
        print("   SISTEMA DE ESTACIONAMENTO   ")
        print("===============================")
        print("1. Entrada de Veiculo")
        print("2. Saida de Veiculo")
        print("3. Cadastro de Mensalistas")
        print("4. Relatorios")
        print("0. Sair")
        
        opcao = input("Escolha uma opcao: ")
        
        if opcao == '1':
            registrar_entrada()
        elif opcao == '2':
            registrar_saida()
        elif opcao == '3':
            gerenciar_mensalistas()
        elif opcao == '4':
            gerar_relatorios()
        elif opcao == '0':
            salvar_dados()
            print("Saindo do programa...")
            break
        else:
            print("Opcao invalida.")

if __name__ == "__main__":
    menu_principal()