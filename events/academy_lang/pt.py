"""Miel Academy em português do Brasil. Mesma estrutura e ordem de events/academy_content.py (respostas do quiz na mesma ordem)."""
# flake8: noqa
M = {
    "decouvrir": {
        "title": "Conhecer o Miel e seu assistente",
        "text": [
            "O Miel é um site interativo que guia o organizador em cada etapa do evento: casamento, aniversário, batizado, jantar ou evento corporativo.",
            "Tudo começa em “✨ Novo evento”. Depois, o assistente faz as perguntas uma por uma: tipo, nome, data, locais, idiomas, serviços. O botão Pausa guarda o ponto exato, e o botão Menu permite voltar a qualquer parte.",
            "Os serviços são escolhidos por evento: convite e confirmação de presença, lista de presentes, mapa de mesas, Alerter, mural de mensagens, momentos especiais e site de casamento. Você pode adicioná-los ou removê-los a qualquer momento.",
            "O painel reúne tudo: respostas, pessoas confirmadas, chegadas no grande dia, orçamento, links para compartilhar. Para um profissional, é a tela para mostrar ao cliente nas reuniões.",
        ],
        "exercise": "Crie um evento de teste (por exemplo “Casamento demo”), avance no assistente até os serviços, pause e depois retome pelo menu.",
        "quiz": [
            {"q": "Como o assistente guia você na criação de um evento?", "a": ["Com um único formulário longo", "Com perguntas uma por uma, que podem ser pausadas", "É preciso preencher tudo pela administração"]},
            {"q": "O que faz o botão Pausa do assistente?", "a": ["Apaga as respostas", "Guarda o ponto exato para retomar depois", "Envia o convite"]},
            {"q": "Os serviços de um evento…", "a": ["são escolhidos de uma vez por todas", "são escolhidos por evento e podem mudar a qualquer momento", "são os mesmos para todos os eventos"]},
            {"q": "Onde ver de relance as respostas, o orçamento e as chegadas?", "a": ["No painel", "Só nos e-mails", "No telão"]},
            {"q": "O Miel serve para organizar…", "a": ["só casamentos", "casamentos, aniversários, batizados, jantares e eventos corporativos", "só eventos corporativos"]},
        ],
    },
    "invitations": {
        "title": "Convites, confirmação e acessibilidade",
        "text": [
            "O convite tem vários modelos (Botânico, Moderno, Rosa romântico, Minimalista escandinavo, Luxo dourado). A foto é enquadrada com um ponto de foco e um zoom, para um resultado nítido no celular e em PDF.",
            "Cada convidado recebe um link. Ele responde (confirmação de presença) no seu idioma: o Miel oferece nove idiomas, entre eles o lingala, o suaíli, o chinês e o japonês. Acompanhantes e crianças são contados à parte.",
            "O organizador escolhe quais necessidades perguntar: audição (e língua de sinais), mobilidade, visão, alimentação, outras. Essas informações servem depois para o mapa de mesas e para o grande dia.",
            "Dica profissional: confira com o cliente o idioma principal de cada família antes do envio e teste você mesmo o link em um celular.",
        ],
        "exercise": "No seu evento de teste, escolha um modelo de convite, enquadre a foto, adicione um segundo idioma e depois responda você mesmo à confirmação pelo celular.",
        "quiz": [
            {"q": "Quantos idiomas o Miel oferece aos convidados?", "a": ["2", "9", "12"]},
            {"q": "Quem escolhe as necessidades de acessibilidade perguntadas na confirmação?", "a": ["O organizador", "Cada convidado, ao acaso", "Ninguém, todas são sempre perguntadas"]},
            {"q": "Para que servem as necessidades informadas pelos convidados?", "a": ["Para nada, só ficam guardadas", "Para o mapa de mesas e a organização do grande dia", "Para calcular o preço"]},
            {"q": "Como ajustar a foto do convite?", "a": ["Com um ponto de foco e um zoom", "É preciso editá-la em outro lugar", "Não é possível"]},
            {"q": "Antes de enviar os convites de um cliente, um profissional deve…", "a": ["enviar sem testar", "testar o link em um celular e conferir os idiomas", "imprimir todos os convites"]},
        ],
    },
    "tables": {
        "title": "Convidados e mapa de mesas",
        "text": [
            "As categorias (família, amigos, colegas…) servem para agrupar os convidados. As mesas de honra são gerenciadas à parte.",
            "A distribuição automática propõe um mapa que leva em conta as categorias, os idiomas de conversa, as crianças (com os pais abaixo de uma idade escolhida, ou na mesa das crianças) e as necessidades (mobilidade perto da entrada, audição perto do palco).",
            "Depois, você pode mover cada pessoa manualmente. O mapa é exportado em PDF A4 ou em cartaz SVG grande para a gráfica.",
            "Dica profissional: peça ao cliente para aprovar o mapa duas semanas antes e depois congele; as respostas atrasadas são acomodadas manualmente.",
        ],
        "exercise": "Adicione três categorias e uns dez convidados de teste, rode a distribuição automática e depois mova duas pessoas manualmente.",
        "quiz": [
            {"q": "A distribuição automática leva em conta…", "a": ["só a ordem de chegada das respostas", "as categorias, os idiomas, as crianças e as necessidades", "o nome dos convidados"]},
            {"q": "Depois da distribuição automática, dá para mover uma pessoa?", "a": ["Sim, manualmente", "Não, é preciso recomeçar", "Só pela administração"]},
            {"q": "Onde acomodar primeiro um convidado com mobilidade reduzida?", "a": ["No fundo do salão", "Perto da entrada e das passagens", "Tanto faz"]},
            {"q": "Quais formatos de impressão existem para o mapa?", "a": ["PDF A4 e cartaz SVG grande", "Só uma captura de tela", "Word"]},
            {"q": "Quando o cliente deve aprovar o mapa?", "a": ["No próprio dia", "Cerca de duas semanas antes, e depois congelar", "Nunca"]},
        ],
    },
    "alerter": {
        "title": "Alerter: tarefas, lembretes, orçamento e delegados",
        "text": [
            "O Alerter é a lista de tarefas. Cada tarefa tem data e horário editáveis; enquanto você não os alterar, o Miel os recalcula sozinho a partir da data do evento (“↺ voltar ao automático”).",
            "Para cada tarefa, você escolhe quando os lembretes saem: 1 semana, 3 dias, 1 dia, 3 h, 1 h antes ou na hora. Os lembretes chegam por e-mail, no Miel (sino e assistente) e no Telegram se a conta estiver vinculada.",
            "As funções permitem delegar: padrinho, bufê, DJ… Cada delegado recebe seus próprios lembretes.",
            "O orçamento acompanha os gastos por item; o Miel avisa em 80 % e acima de 100 %.",
        ],
        "exercise": "Crie uma tarefa “Confirmar o bufê”, mude a data, escolha dois momentos de lembrete e depois delegue a uma função “Bufê”.",
        "quiz": [
            {"q": "O que acontece com uma tarefa cuja data você não mudou?", "a": ["Ela fica fixa", "O Miel a recalcula a partir da data do evento", "Ela é apagada"]},
            {"q": "Como chegam os lembretes?", "a": ["E-mail, Miel (sino e assistente) e Telegram se vinculado", "Só por correio", "Só por SMS"]},
            {"q": "O que faz o botão “↺ voltar ao automático”?", "a": ["Apagar a tarefa", "Deixar o Miel calcular a data de novo", "Mudar o idioma"]},
            {"q": "Para que servem as funções?", "a": ["Para delegar tarefas com seus próprios lembretes", "Para mudar as cores", "Para bloquear convidados"]},
            {"q": "Quando o Miel avisa sobre o orçamento?", "a": ["Nunca", "Em 80 % e acima de 100 %", "Só em 10 %"]},
        ],
    },
    "jour-j": {
        "title": "O grande dia: mural, momentos especiais, telão, ao vivo",
        "text": [
            "O mural de mensagens recebe as mensagens dos convidados; as fotos e vídeos vão direto para o grupo do Telegram do evento.",
            "Os momentos especiais (revelação com contagem regressiva e foto, mensagem surpresa, contagem regressiva até um horário) aparecem ao mesmo tempo nos celulares e no telão.",
            "O telão mostra as mensagens ao vivo, com legendas, visuais musicais e o botão “🎶 Tocar a música” para tocar a música escolhida.",
            "A transmissão ao vivo (YouTube, Vimeo ou Facebook) permite que os convidados ausentes acompanhem a cerimônia pelo site e pelo mural; o telão também pode exibi-la.",
            "Dica profissional: teste o telão e o som no salão na véspera, com o cabo real e a conexão real.",
        ],
        "exercise": "Abra o telão do seu evento de teste, publique uma mensagem pelo celular, prepare um momento especial “mensagem surpresa” e lance-o.",
        "quiz": [
            {"q": "Para onde vão as fotos e vídeos enviados pelos convidados?", "a": ["Para o grupo do Telegram do evento", "Elas se perdem", "Para um e-mail a cada convidado"]},
            {"q": "Onde os momentos especiais aparecem?", "a": ["Só na administração", "Ao mesmo tempo nos celulares e no telão", "Só no papel"]},
            {"q": "Por que é preciso tocar em “🎶 Tocar a música”?", "a": ["Os navegadores exigem um gesto antes de tocar som", "Para pagar a música", "Para gravá-la"]},
            {"q": "Quais links de transmissão ao vivo o Miel aceita?", "a": ["Qualquer site", "YouTube, Vimeo ou Facebook", "Só arquivos MP4"]},
            {"q": "Quando testar o telão?", "a": ["Nunca, sempre funciona", "Na véspera, no salão, com o equipamento real", "Depois do evento"]},
        ],
    },
    "pro": {
        "title": "Trabalhar como profissional com o Miel",
        "text": [
            "O Miel Pro reúne todos os seus eventos em um painel. A cota conta os eventos ativos ao mesmo tempo (Pro 5 ou Pro 12): um evento passado libera sua vaga.",
            "Seu logo aparece nos convites e no site dos seus clientes. O link de “acesso do cliente” permite que o cliente acompanhe o evento (respostas, pessoas confirmadas, tarefas) sem conta e sem poder estragar nada.",
            "Para pessoas físicas, o Miel começa com um teste grátis de 5 dias para 5 pessoas; os planos são pagos uma única vez por evento, sem assinatura. Os convidados nunca pagam.",
            "O certificado “Parceiro Miel certificado” vale por 2 anos. Ele certifica o uso da ferramenta Miel e não é um diploma oficial: apresente-o assim aos seus clientes.",
        ],
        "exercise": "Abra seu espaço Pro, adicione seu logo, vincule seu evento de teste ao Pro e crie o link de acesso do cliente; abra esse link em uma janela anônima.",
        "quiz": [
            {"q": "O que a cota do Miel Pro conta?", "a": ["O número total de eventos de todos os tempos", "Os eventos ativos ao mesmo tempo", "O número de convidados"]},
            {"q": "O que o link de acesso do cliente permite?", "a": ["Acompanhar o evento sem conta, somente leitura", "Apagar o evento", "Mudar o plano"]},
            {"q": "Os convidados pagam alguma coisa?", "a": ["Sim, 1 € cada um", "Nunca", "Só pela confirmação"]},
            {"q": "Como apresentar o certificado Miel a um cliente?", "a": ["Como um diploma oficial do governo", "Como uma certificação da ferramenta Miel, válida por 2 anos", "Como uma licença de agência de viagens"]},
            {"q": "Quanto dura o teste grátis para uma pessoa física?", "a": ["5 dias, para 5 pessoas", "1 ano", "Não há teste"]},
        ],
    },
}
