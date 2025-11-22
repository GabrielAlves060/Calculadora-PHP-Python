import requests
import time
import operator 
import re # Necessário para a nova lógica de substituição de números

class CalculadoraClient:
    def __init__(self, base_url, max_retries=3, retry_delay=1):
        # URL base do servidor PHP.
        self.base_url = base_url
        # POLÍTICA DE RETRY: Número máximo de tentativas de requisição.
        self.max_retries = max_retries
        # POLÍTICA DE RETRY: Atraso em segundos entre as tentativas.
        self.retry_delay = retry_delay
        # Mapeamento de funções do Python para o código de operação do PHP
        self.op_map = {
            operator.add: (1, '+'), 
            operator.sub: (2, '-'), 
            operator.mul: (3, '*'), 
            operator.truediv: (4, '/'), 
            operator.pow: (5, '**')
        }

    def _request(self, payload):
        
        # Método central que envia a requisição POST ao servidor com a Política de Retry implementada.
    
        # Aviso de comunicação com o servidor
        print("    -> Enviando requisição para o Servidor...")
        tentativas = 0

        # 🟢 POLÍTICA DE RETRY: Início do loop de tentativas
        while tentativas < self.max_retries:
            tentativas += 1
            print(f"    -> Tentativa {tentativas} de {self.max_retries}...")

            try:
                # ENVIO DA REQUISIÇÃO: Envia o payload via POST para a URL base.
                response = requests.post(self.base_url, data=payload, timeout=5) 

                # Checa se o código de status é de sucesso (200 a 299)
                if response.status_code >= 200 and response.status_code < 300:
                    try:
                        # Retorna a resposta JSON do PHP
                        return response.json()
                    except:
                        # Falha na leitura da resposta (JSON inválido)
                        return {"erro": "Resposta inválida (JSON) do servidor."}
                
                # Se o status for erro HTTP (4xx ou 5xx)
                else:
                    print(f"    -> ❌ HTTP {response.status_code}: {response.text}")
                    # POLÍTICA DE RETRY: Pausa antes de tentar novamente
                    time.sleep(self.retry_delay)
                    continue # Volta para o topo do loop

            # Captura erros de conexão (timeouts, DNS, falhas de SSL)
            except requests.exceptions.RequestException as e:
                print(f"    -> ❌ Erro de conexão: {e}")
                # POLÍTICA DE RETRY: Pausa antes de tentar novamente
                time.sleep(self.retry_delay)
                continue # Volta para o topo do loop
        
        # POLÍTICA DE RETRY: Se o loop terminar sem sucesso, retorna erro.
        return {"erro": "Falha após múltiplas tentativas."}

    def decomposicao_automatica(self, expressao):

        print("\n[CLIENTE] Analisando e realizando a decomposição...")
        
        # O restante do código da classe Decompositor (que lida com a sobrecarga de operadores)
        # é mantido, pois é a lógica central para a Opção 7. Note que ele invoca self._request()
        # múltiplas vezes (uma vez por operação).
        class Decompositor(float):
            # ... (Lógica do Decompositor permanece inalterada)
            def _operar_remoto(self, outro, op_func):
                # Garante que o outro operando seja um número
                outro_valor = float(outro)
                
                op_code, op_simbolo = self.outer.op_map[op_func]
                
                # Aviso de passo
                print(f"[CLIENTE] ➡️ Passo: {float(self)} {op_simbolo} {outro_valor}")
                
                # Prepara o payload para a requisição básica
                payload = {
                    "operacao": op_code, 
                    "oper1": float(self),
                    "oper2": outro_valor
                }
                
                # ENVIO DA REQUISIÇÃO: Chama o método central _request (com Retry)
                resposta = self.outer._request(payload)

                if resposta.get("erro"):
                    # Levanta um erro se o servidor falhar, interrompendo a decomposição
                    raise ValueError(f"Erro no servidor: {resposta['erro']}")
                
                resultado = resposta.get("resultado")
                print(f"[CLIENTE] ✅ Resultado parcial: {resultado}")
                
                return Decompositor(resultado)

            # Sobrescreve as operações aritméticas... (omissão por brevidade)
            def __add__(self, outro):
                return self._operar_remoto(outro, operator.add)
            def __sub__(self, outro):
                return self._operar_remoto(outro, operator.sub)
            def __mul__(self, outro):
                return self._operar_remoto(outro, operator.mul)
            def __truediv__(self, outro):
                return self._operar_remoto(outro, operator.truediv)
            def __pow__(self, outro):
                return self._operar_remoto(outro, operator.pow)
            
            __radd__ = __add__
            __rsub__ = __sub__
            __rmul__ = __mul__
            __rtruediv__ = __truediv__
            __rpow__ = __pow__
            
            outer = self 
        
        try:
            # 1. Pré-processamento
            expressao_limpa = expressao.replace(',', '.')
            
            # 2. Envolvimento dos números na classe Decompositor
            def wrap_number(match):
                return f"Decompositor({match.group(0)})"
            
            expressao_wrap = re.sub(r'(\b\d+(\.\d+)?\b)', wrap_number, expressao_limpa)
            
            # 3. Execução Final: eval() orquestra as chamadas ao servidor.
            resultado_final = eval(expressao_wrap, {"Decompositor": Decompositor}, {})
            
            return {"resultado": float(resultado_final)}
            
        except ValueError as e:
            return {"erro": str(e)}
        except (NameError, TypeError, SyntaxError) as e:
            return {"erro": f"Erro de sintaxe na expressão local: {e}"}

    #Interface Textual (MENU)
    def menu(self):
        while True:
            print("\n=== Cliente Calculadora Remota ===")
            print("1 - Soma")
            print("2 - Subtração")
            print("3 - Multiplicação")
            print("4 - Divisão")
            print("5 - Potenciação")
            print("6 - Expressão Completa (Servidor)")
            print("7 - Expressão Decomposta (Cliente, Automático)")
            print("0 - Sair")

            op_raw = input("Opção: ").strip()

            if op_raw == "0":
                print("Encerrando...")
                break

            if op_raw not in ["1", "2", "3", "4", "5", "6", "7"]: 
                print("Opção inválida.")
                continue

            op = int(op_raw)
            payload = {}
            resultado = None

            # --- Opção 7: Decomposição Automática (Cliente) ---
            if op == 7:
                expressao = input("Digite a expressão (Ex: (10 + 15) * 5): ").strip()
                if not expressao:
                    print("A expressão não pode estar vazia.")
                    continue
                
                resultado = self.decomposicao_automatica(expressao)
            
            else:
                if op <= 5:
                    try:
                        o1 = input("Operando 1: ").strip()
                        o2 = input("Operando 2: ").strip()
                        
                        float(o1)
                        float(o2) 
                        
                        payload = {
                            "operacao": op,
                            "oper1": o1,
                            "oper2": o2
                        }
                    except ValueError:
                        print("Erro: Operandos devem ser numéricos.")
                        continue
                
                elif op == 6:
                    expressao = input("Digite a expressão (Ex: (10 + 15) * 5): ").strip()
                    if not expressao:
                        print("A expressão não pode estar vazia.")
                        continue
                        
                    payload = {
                        "operacao": op,
                        "expressao": expressao
                    }
                
                # ENVIO DA REQUISIÇÃO: Chamada única para o Servidor (Opções 1-6)
                print("\n[CLIENTE] ➡️ Enviando o cálculo completo para o Servidor...")
                resultado = self._request(payload)
    
            # --- Bloco final de impressão ---
            if resultado and resultado.get("erro"):
                print("ERRO:", resultado["erro"])
            elif resultado:
                print("Resultado Final:", resultado.get("resultado"))

if __name__ == "__main__":
    client = CalculadoraClient("http://localhost/calculadora_remota/calculadora.php")
    client.menu()