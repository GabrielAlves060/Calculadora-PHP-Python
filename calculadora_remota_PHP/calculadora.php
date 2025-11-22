<?php
// Calculadora remota via POST
// Servidor de aplicação PHP para processar requisições da calculadora.

// Função para validar e converter valores
function getPostValue($key) {
    // Retorna o valor de POST como float se a chave existir. Retorna null se não existir.
    return isset($_POST[$key]) ? floatval($_POST[$key]) : null;
}

// 1. LEITURA DE PARÂMETROS
// Tenta ler os dois operandos (usados nas operações 1-5)
$oper1 = getPostValue('oper1');
$oper2 = getPostValue('oper2');
// Lê o código da operação, convertendo para inteiro
$operacao = isset($_POST['operacao']) ? intval($_POST['operacao']) : null;
// Parâmetro para a Expressão Completa (usado no código 6)
$expressao = isset($_POST['expressao']) ? $_POST['expressao'] : null;

$resultado = null;
$erro = null;

if ($operacao === null) {
    $erro = "Parâmetros inválidos. Envie 'operacao' via POST.";
} 
// Lógica para operações básicas e Potenciação (1 a 5)
elseif ($operacao >= 1 && $operacao <= 5) {
    // Todas as operações 1 a 5 exigem dois operandos.
    if ($oper1 === null || $oper2 === null) {
        $erro = "As operações 1 a 5 exigem 'oper1' e 'oper2' numéricos.";
    } else {
        // Se os parâmetros existirem, executa a operação.
        switch ($operacao) {
            case 1: // Soma (oper1 + oper2)
                $resultado = $oper1 + $oper2;
                break;
            case 2: // Subtração (oper1 - oper2)
                $resultado = $oper1 - $oper2;
                break;
            case 3: // Multiplicação (oper1 * oper2)
                $resultado = $oper1 * $oper2;
                break;
            case 4: // Divisão (oper1 / oper2)
                if ($oper2 == 0) {
                    $erro = "Erro: divisão por zero.";
                } else {
                    $resultado = $oper1 / $oper2;
                }
                break;
            case 5: // Potenciação (oper1 ^ oper2)
                $resultado = pow($oper1, $oper2);
                break;
        }
    }
}
// Lógica para Expressão Completa (código 6)
elseif ($operacao === 6) {
    // A operação 6 exige o parâmetro 'expressao'.
    if (!$expressao) {
        $erro = "A operação 6 exige o parâmetro 'expressao' como uma string.";
    } else {
        $expressao_limpa = str_replace(',', '.', $expressao);

        // Verifica se a string contém APENAS caracteres matemáticos básicos e números.
        if (preg_match('/^[0-9\s\.\+\-\*\/\(\)]+$/', $expressao_limpa)) {
            try {
                // 'return' garante que apenas o resultado do cálculo seja retornado à variável.
                $resultado = eval("return $expressao_limpa;");

                if ($resultado === false || $resultado === null) {
                    $erro = "Erro de sintaxe na expressão matemática.";
                }
            } catch (\ParseError $e) {
                $erro = "Erro de sintaxe na expressão: " . $e->getMessage();
            }
        } else {
            $erro = "Expressão contém caracteres inválidos ou não matemáticos.";
        }
    }
} 
// Lógica para Operação Inválida (código fora do intervalo 1-6)
else {
    $erro = "Operação inválida. Use 1 (soma), 2 (subtração), 3 (multiplicação), 4 (divisão), 5 (potenciação) ou 6 (expressão).";
}

// 3. Retorno em JSON
// Define o cabeçalho para garantir que o cliente (Python) espere um JSON
header('Content-Type: application/json');

if ($erro) {
    // Retorna apenas a mensagem de erro em formato JSON
    echo json_encode(["erro" => $erro]);
} else {
    // Constrói a resposta de sucesso com o código da operação e o resultado
    $response = [
        "operacao" => $operacao,
        "resultado" => $resultado
    ];

    // Inclui os operandos originais/expressão na resposta para rastreamento
    if ($operacao >= 1 && $operacao <= 5) {
        $response["oper1"] = $oper1;
        $response["oper2"] = $oper2;
    } elseif ($operacao === 6) {
        $response["expressao"] = $expressao;
    }
    // Retorna a resposta completa em formato JSON
    echo json_encode($response);
}
?>