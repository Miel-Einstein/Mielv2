"""Réponses de l'aide de Miel en espagnol (es) et en portugais du Brésil (pt).

Clé = clé de l'entrée dans events/help_kb.py ; valeur = (question, réponse, [libellés des boutons dans l'ordre]).
"""
# flake8: noqa
TR = {
    'about': {
        'es': ('¿Qué es Miel?', 'Soy Miel, la plataforma que te ayuda a organizar tu evento: boda, cumpleaños, bautizo y más. Te muestro cómo completar cada paso, uno a uno, para cada servicio: tarjeta de invitación y confirmación, distribución de mesas, lista de regalos, Alerter, muro de deseos, momentos destacados y web de boda. No soy un humano: respondo con lo que sé de mí.', ['Ver los servicios']),
        'pt': ('O que é o Miel?', 'Eu sou o Miel, a plataforma que ajuda você a organizar seu evento: casamento, aniversário, batizado e muito mais. Mostro como preencher cada etapa, uma por uma, para cada serviço: convite e confirmação de presença, mapa de mesas, lista de presentes, Alerter, mural de mensagens, momentos especiais e site de casamento. Não sou humano: respondo com o que sei sobre mim.', ['Ver os serviços']),
    },
    'about-how': {
        'es': ('¿Cómo funcionas?', 'Te hago las preguntas una a una, en orden: idiomas, título, fecha y lugares, fotos, servicios y luego cada servicio que hayas elegido. Cada respuesta se guarda al instante. Puedes pausar, volver a un paso con «☰ Pasos» y tocar «💡 Ayuda» si te atascas.', ['Ver los pasos']),
        'pt': ('Como você funciona?', 'Faço as perguntas uma por uma, em ordem: idiomas, título, data e locais, fotos, serviços e depois cada serviço escolhido. Cada resposta é salva na hora. Você pode pausar, voltar a uma etapa com “☰ Etapas” e tocar em “💡 Ajuda” se travar.', ['Ver as etapas']),
    },
    'about-who': {
        'es': ('¿Quién creó Miel?', 'Me creó un desarrollador independiente, propietario de mi código, mi diseño, mi nombre y mi logotipo. Estoy en beta privada: por ahora solo pueden usarme sus amigos y su familia.', []),
        'pt': ('Quem criou o Miel?', 'Fui criado por um desenvolvedor independente, dono do meu código, design, nome e logo. Estou em beta privado: por enquanto, só amigos e familiares dele podem me usar.', []),
    },
    'terms': {
        'es': ('¿Qué dicen las condiciones de uso?', 'En resumen: estoy en beta privada y soy gratuito. Nunca envío a sabiendas tus datos ni los de tus invitados a terceros. Te comprometes a no sabotearme ni piratearme, a no copiar mis ideas, a usarme solo para eventos personales y a dar opiniones constructivas. Cualquier transacción se considera una donación voluntaria. Como estoy en pruebas, puede haber errores, y el desarrollador no se hace responsable de ellos.', []),
        'pt': ('O que dizem os termos de uso?', 'Em resumo: estou em beta privado e sou gratuito. Nunca envio intencionalmente seus dados ou os dos seus convidados a terceiros. Você se compromete a não me sabotar nem invadir, a não copiar minhas ideias, a me usar só para eventos pessoais e a dar opiniões construtivas. Qualquer transação é considerada uma doação voluntária. Como estou em teste, podem ocorrer erros, e o desenvolvedor não se responsabiliza por eles.', []),
    },
    'terms-beta': {
        'es': ('¿Quién puede usar Miel durante la beta?', 'Por ahora estoy en beta privada: solo pueden registrarse los amigos y la familia del desarrollador, y es gratis. Más adelante me abriré a todo el mundo, con un precio por evento.', []),
        'pt': ('Quem pode usar o Miel durante o beta?', 'Por enquanto estou em beta privado: só amigos e familiares do desenvolvedor podem se cadastrar, e é grátis. Mais tarde vou abrir para todo mundo, com um preço por evento.', []),
    },
    'terms-rules': {
        'es': ('¿A qué me comprometo?', 'Al registrarte, te comprometes a: no sabotear, piratear ni dañar mi imagen; no copiar ni atribuirte mis ideas; usarme solo para organizar eventos personales (sin reventa ni uso profesional); y ayudarme a crecer con opiniones constructivas.', []),
        'pt': ('Com o que eu me comprometo?', 'Ao se cadastrar, você se compromete a: não sabotar, invadir nem prejudicar minha imagem; não copiar nem se apropriar das minhas ideias; me usar só para organizar eventos pessoais (sem revenda nem uso profissional); e me ajudar a crescer com opiniões construtivas.', []),
    },
    'terms-ip': {
        'es': ('¿De quién son el código y el diseño de Miel?', 'Mi código, mi diseño, el nombre «Miel», mi logotipo y mis funciones pertenecen al desarrollador. Solo algunas partes del diseño proceden de una plantilla de HTML Codex, usada según sus condiciones. Tus textos, tus fotos y los datos de tus invitados siguen siendo tuyos.', []),
        'pt': ('De quem são o código e o design do Miel?', 'Meu código, meu design, o nome “Miel”, meu logo e minhas funções pertencem ao desenvolvedor. Só algumas partes do design vêm de um modelo da HTML Codex, usado conforme seus termos. Seus textos, fotos e dados dos convidados continuam sendo seus.', []),
    },
    'terms-bugs': {
        'es': ('¿Quién es responsable si hay un error?', 'Todavía estoy en pruebas, así que puede haber errores. Las condiciones indican que el desarrollador no puede ser responsable de las molestias de la versión beta. Tu trabajo se guarda sobre la marcha; si algo no funciona, descríbemelo aquí para que mi equipo lo corrija.', []),
        'pt': ('Quem é responsável se houver um erro?', 'Ainda estou em teste, então podem ocorrer erros. Os termos dizem que o desenvolvedor não pode ser responsabilizado por transtornos na versão beta. Seu trabalho é salvo à medida que você avança; se algo não funcionar, descreva aqui para que minha equipe corrija.', []),
    },
    'terms-donation': {
        'es': ('¿Por qué una transacción es una «donación voluntaria»?', 'Durante la beta soy gratuito y no vendo nada. Si aun así decides dar dinero, las condiciones lo consideran una donación voluntaria para apoyar mi desarrollo, no una compra.', []),
        'pt': ('Por que uma transação é uma “doação voluntária”?', 'Durante o beta, sou gratuito e não vendo nada. Se mesmo assim você decidir dar dinheiro, os termos consideram isso uma doação voluntária para apoiar meu desenvolvimento, não uma compra.', []),
    },
    'bot-reopen': {
        'es': ('¿Cómo vuelvo a abrir el asistente de Miel?', 'Toca el botón dorado «🍯 Miel» abajo a la derecha de la pantalla: retomo exactamente donde lo dejaste.', ['Muéstrame el botón']),
        'pt': ('Como reabro o assistente do Miel?', 'Toque no botão dourado “🍯 Miel” no canto inferior direito da tela: retomo exatamente de onde você parou.', ['Mostre o botão']),
    },
    'bot-close': {
        'es': ('¿Cómo cierro el asistente?', 'Toca ✕ arriba a la derecha, pulsa Esc o toca fuera de la ventana. No se pierde nada: todo se guarda sobre la marcha.', []),
        'pt': ('Como fecho o assistente?', 'Toque em ✕ no canto superior direito, pressione Esc ou toque fora da janela. Nada se perde: tudo é salvo à medida que você avança.', []),
    },
    'bot-steps': {
        'es': ('¿Cómo vuelvo a un paso anterior?', 'En el asistente, toca «☰ Pasos» abajo: se abre la lista de todos los pasos; elige el que quieras cambiar. Tus respuestas anteriores siguen guardadas.', ['Muéstrame «Pasos»']),
        'pt': ('Como volto a uma etapa anterior?', 'No assistente, toque em “☰ Etapas” embaixo: a lista de todas as etapas se abre; escolha a que quer mudar. Suas respostas anteriores continuam salvas.', ['Mostre “Etapas”']),
    },
    'bot-pause': {
        'es': ('¿Puedo parar y seguir más tarde?', 'Sí. Toca «⏸ Pausa» o simplemente cierra el asistente: tu avance se guarda en tu cuenta. Retomarás en el mismo punto, incluso desde otro dispositivo.', []),
        'pt': ('Posso parar e continuar depois?', 'Sim. Toque em “⏸ Pausa” ou simplesmente feche o assistente: seu progresso fica salvo na sua conta. Você retoma no mesmo ponto, até em outro aparelho.', []),
    },
    'bot-lost': {
        'es': ('¿Se guardan mis respuestas?', 'Sí, cada respuesta se guarda en cuanto la confirmas. Si se corta internet, te aviso y vuelvo a intentarlo con la siguiente respuesta.', []),
        'pt': ('Minhas respostas ficam salvas?', 'Sim, cada resposta é salva assim que você a confirma. Se a internet cair, eu aviso e tento de novo na próxima resposta.', []),
    },
    'bot-section': {
        'es': ('¿Cómo completo esta sección?', 'Cada paso tiene su propia explicación: dime cuál te da problemas o pregunta con tus palabras («foto», «fecha», «mesas»…). También puedes saltarte el paso y volver con «☰ Pasos».', []),
        'pt': ('Como preencho esta seção?', 'Cada etapa tem sua própria explicação: diga qual está dando trabalho ou pergunte com suas palavras (“foto”, “data”, “mesas”…). Você também pode pular a etapa e voltar com “☰ Etapas”.', []),
    },
    'bot-voice': {
        'es': ('¿Puede hablarme el asistente?', 'Sí: toca 🔊 arriba en mi ventana y leeré mis mensajes en voz alta, y «↻» para volver a escuchar. La voz es la de tu teléfono o tu ordenador; todavía no existe en lingala.', ['Muéstrame 🔊']),
        'pt': ('O assistente pode falar comigo?', 'Sim: toque em 🔊 no alto da minha janela e eu leio minhas mensagens em voz alta, e em “↻” para ouvir de novo. A voz é a do seu celular ou computador; ainda não existe em lingala.', ['Mostre 🔊']),
    },
    'bot-history': {
        'es': ('¿Dónde veo lo que ya he respondido?', 'Toca «💬 Historial» abajo en el asistente: se muestra toda la conversación.', ['Muéstrame «Historial»']),
        'pt': ('Onde vejo o que já respondi?', 'Toque em “💬 Histórico” embaixo no assistente: a conversa inteira aparece.', ['Mostre “Histórico”']),
    },
    'bot-preview': {
        'es': ('¿Cómo veo el resultado antes de enviar?', 'Toca «👁 Vista previa» abajo en el asistente: ves tu tarjeta de invitación en directo, en cada idioma. Para la web, usa «👁 Ver el sitio» en el paso del sitio.', ['Muéstrame «Vista previa»']),
        'pt': ('Como vejo o resultado antes de enviar?', 'Toque em “👁 Pré-visualização” embaixo no assistente: você vê seu convite ao vivo, em cada idioma. Para o site, use “👁 Ver o site” na etapa do site.', ['Mostre “Pré-visualização”']),
    },
    'ui-language': {
        'es': ('¿Cómo cambio el idioma de Miel?', 'Toca 🎨 arriba en la pantalla y luego «Idioma de Miel»: francés, inglés, italiano, lingala, chino, suajili, japonés, español o portugués. Es solo para ti; los idiomas de tus invitados se eligen en el asistente.', ['Abrir las preferencias']),
        'pt': ('Como mudo o idioma do Miel?', 'Toque em 🎨 no alto da tela e depois em “Idioma do Miel”: francês, inglês, italiano, lingala, chinês, suaíli, japonês, espanhol ou português. É só para você; os idiomas dos seus convidados são escolhidos no assistente.', ['Abrir as preferências']),
    },
    'event-languages': {
        'es': ('¿En qué idiomas verán mis invitados la invitación?', 'En los que elijas en el paso «Idiomas» (francés, inglés, italiano, lingala, chino, suajili, japonés, español, portugués). No traduzco automáticamente: escribes tus textos en cada idioma y te señalo los que faltan. Cada invitado elige su idioma con las banderas.', ['Ir a este paso']),
        'pt': ('Em quais idiomas meus convidados verão o convite?', 'Nos que você escolher na etapa “Idiomas” (francês, inglês, italiano, lingala, chinês, suaíli, japonês, espanhol, português). Não traduzo automaticamente: você escreve seus textos em cada idioma e eu aponto os que faltam. Cada convidado escolhe o idioma pelas bandeiras.', ['Ir para esta etapa']),
    },
    'step-type': {
        'es': ('¿Qué tipo de evento elijo?', 'Elige el más parecido a tu celebración: adapto la lista de tareas de partida, las categorías de invitados y los servicios. Por ahora, la web es solo para bodas.', ['Ir a este paso']),
        'pt': ('Qual tipo de evento escolher?', 'Escolha o mais próximo da sua comemoração: adapto a lista de tarefas inicial, as categorias de convidados e os serviços. Por enquanto, o site é só para casamentos.', ['Ir para esta etapa']),
    },
    'step-title': {
        'es': ('¿Qué pongo como título?', 'Normalmente los nombres, p. ej. «Awa & Daniel», y luego una frase corta como «Nos casamos». Escríbelos en cada idioma del evento: aparecen en la tarjeta, en la web y en la pantalla gigante.', ['Ir a este paso']),
        'pt': ('O que coloco como título?', 'Normalmente os nomes, ex. “Awa & Daniel”, e depois uma frase curta como “Vamos nos casar”. Escreva em cada idioma do evento: eles aparecem no convite, no site e no telão.', ['Ir para esta etapa']),
    },
    'step-date': {
        'es': ('¿Cómo indico la fecha y los lugares?', 'En el paso «Fecha y lugares»: la fecha, la hora de inicio y luego cada lugar en orden (ayuntamiento, iglesia, celebración…) con sus horarios. Puedes cambiar la fecha cuando quieras; los recordatorios del Alerter se recalculan solos.', ['Ir a este paso']),
        'pt': ('Como informo a data e os locais?', 'Na etapa “Data e locais”: a data, o horário de início e depois cada local em ordem (cartório, igreja, recepção…) com seus horários. Você pode mudar a data quando quiser; os lembretes do Alerter se recalculam sozinhos.', ['Ir para esta etapa']),
    },
    'gps': {
        'es': ('¿Cómo encuentro las coordenadas GPS de un lugar?', 'Abre Google Maps y haz clic derecho (o pulsación larga en el móvil) sobre el sitio: los dos números de arriba son la latitud y la longitud. Cópialos en los campos del lugar; la página «Cómo llegar» de los invitados los usa.', ['Ir a este paso']),
        'pt': ('Como encontro as coordenadas GPS de um local?', 'Abra o Google Maps e clique com o botão direito (ou toque longo no celular) no lugar: os dois números no alto são a latitude e a longitude. Copie nos campos do local; a página “Como chegar” dos convidados usa esses dados.', ['Ir para esta etapa']),
    },
    'photos': {
        'es': ('¿Cómo añado o cambio las fotos?', 'En el paso «Fotos»: la foto 1 sirve para la tarjeta y la web; la foto 2, para el carrusel de la web y la distribución de mesas. Elige una foto nítida (JPG o PNG) y luego encuádrala. Para cambiarla, basta con volver a subirla.', ['Ir a este paso']),
        'pt': ('Como adiciono ou troco as fotos?', 'Na etapa “Fotos”: a foto 1 serve para o convite e o site; a foto 2, para o carrossel do site e o mapa de mesas. Escolha uma foto nítida (JPG ou PNG) e depois enquadre. Para trocar, basta enviar de novo.', ['Ir para esta etapa']),
    },
    'crop': {
        'es': ('¿Cómo encuadro mi foto?', 'Toca «✂️ Encuadrar la foto»: arrastra la foto con el dedo o el ratón, ajusta el zoom con el control deslizante, afina con las flechas o toca «Recentrar». El encuadre se usa en todas partes: tarjeta, web, PDF y distribución de mesas.', ['Ir a este paso']),
        'pt': ('Como enquadro minha foto?', 'Toque em “✂️ Enquadrar a foto”: arraste a foto com o dedo ou o mouse, ajuste o zoom com o controle deslizante, refine com as setas ou toque em “Recentralizar”. O enquadramento vale em todo lugar: convite, site, PDF e mapa de mesas.', ['Ir para esta etapa']),
    },
    'services': {
        'es': ('¿Cómo activo o desactivo un servicio?', 'En el paso «Servicios»: toca un recuadro para añadirlo o quitarlo y luego «Confirmar». La tarjeta y la confirmación siempre están incluidas; la web es solo para bodas. Puedes volver a este paso cuando quieras.', ['Ir a este paso']),
        'pt': ('Como ativo ou desativo um serviço?', 'Na etapa “Serviços”: toque em um bloco para adicioná-lo ou removê-lo e depois em “Confirmar”. O convite e a confirmação estão sempre incluídos; o site é só para casamentos. Você pode voltar a esta etapa quando quiser.', ['Ir para esta etapa']),
    },
    'card-template': {
        'es': ('¿Cómo elijo el diseño de la tarjeta?', 'En el paso «Tarjeta»: 5 diseños (Botánico, Moderno, Rosa romántico, Lujo dorado, Minimal escandinavo). Toca uno y luego «👁 Ver la tarjeta» para la vista previa. Los dos últimos usan tu foto de portada como fondo, con un mensaje y un tema que escribes tú.', ['Ir a este paso']),
        'pt': ('Como escolho o design do convite?', 'Na etapa “Convite”: 5 designs (Botânico, Moderno, Rosa romântico, Luxo dourado, Minimalista escandinavo). Toque em um e depois em “👁 Ver o convite” para pré-visualizar. Os dois últimos usam sua foto de capa como fundo, com uma mensagem e um tema escritos por você.', ['Ir para esta etapa']),
    },
    'card-guest': {
        'es': ('¿Cuándo reciben mis invitados su tarjeta?', 'Justo después de responder a la confirmación: cada invitado ve su tarjeta personalizada y puede descargarla en PDF. Su código QR personal abre el muro de deseos, escaneándolo o simplemente tocándolo en el móvil.', []),
        'pt': ('Quando meus convidados recebem o convite?', 'Logo depois de responder à confirmação: cada convidado vê seu convite personalizado e pode baixá-lo em PDF. O QR code pessoal abre o mural de mensagens, escaneando ou simplesmente tocando nele no celular.', []),
    },
    'qr': {
        'es': ('El código QR no funciona, ¿qué hago?', 'En el móvil, el invitado puede simplemente tocar el código QR de su tarjeta, o el botón «💬 Abrir el muro de deseos» justo debajo. En papel hay que escanearlo con la cámara; comprueba que la impresión sea nítida y lo bastante grande (2 cm como mínimo).', []),
        'pt': ('O QR code não funciona, o que faço?', 'No celular, o convidado pode simplesmente tocar no QR code do convite ou no botão “💬 Abrir o mural de mensagens” logo abaixo. No papel, é preciso escanear com a câmera; confira se a impressão está nítida e grande o bastante (no mínimo 2 cm).', []),
    },
    'send-invites': {
        'es': ('¿Cómo envío la invitación a mis invitados?', 'En el paso «Compartir»: elige WhatsApp, Telegram o correo, yo preparo el mensaje con el enlace y tú solo eliges tus contactos o un grupo. El enlace también está en el panel, en «Enlaces para compartir», con un botón «Copiar».', ['Ir a este paso']),
        'pt': ('Como envio o convite aos meus convidados?', 'Na etapa “Compartilhar”: escolha WhatsApp, Telegram ou e-mail, eu preparo a mensagem com o link e você só escolhe seus contatos ou um grupo. O link também fica no painel, em “Links para compartilhar”, com um botão “Copiar”.', ['Ir para esta etapa']),
    },
    'rsvp-see': {
        'es': ('¿Dónde veo las respuestas de mis invitados?', 'En el panel: las cifras arriba (respuestas, personas confirmadas, niños) y luego la «Lista de respuestas» más abajo, con la categoría, los acompañantes y los idiomas de cada invitado.', ['Abrir el panel']),
        'pt': ('Onde vejo as respostas dos meus convidados?', 'No painel: os números no alto (respostas, pessoas confirmadas, crianças) e depois a “Lista de respostas” mais abaixo, com a categoria, os acompanhantes e os idiomas de cada convidado.', ['Abrir o painel']),
    },
    'rsvp-duplicate': {
        'es': ('Un invitado ha respondido dos veces o se ha equivocado', 'En el panel, abre la «Lista de respuestas» y toca 🗑 junto a la respuesta errónea (dos veces para confirmar). El invitado puede volver a enviar el formulario con los datos correctos.', ['Abrir el panel']),
        'pt': ('Um convidado respondeu duas vezes ou errou', 'No painel, abra a “Lista de respostas” e toque em 🗑 ao lado da resposta errada (duas vezes para confirmar). O convidado pode então enviar o formulário de novo com os dados certos.', ['Abrir o painel']),
    },
    'no-smartphone': {
        'es': ('¿Y los invitados sin smartphone?', 'Puedes completar la confirmación por ellos con el mismo enlace y luego imprimir su tarjeta en PDF: el código QR funciona también en papel. El gran día, márcalos tú mismo como «llegados» en el panel.', []),
        'pt': ('E os convidados sem smartphone?', 'Você pode preencher a confirmação por eles com o mesmo link e depois imprimir o convite em PDF: o QR code funciona também no papel. No grande dia, marque você mesmo que eles “chegaram” no painel.', []),
    },
    'plus-ones': {
        'es': ('¿Cuántos acompañantes puede añadir un invitado?', 'La confirmación ofrece «Acompañantes» con + y −, hasta el máximo fijado para tu evento. Cada acompañante cuenta en las personas confirmadas y en la distribución de mesas.', []),
        'pt': ('Quantos acompanhantes um convidado pode adicionar?', 'A confirmação oferece “Acompanhantes” com + e −, até o máximo definido para o seu evento. Cada acompanhante conta nas pessoas confirmadas e no mapa de mesas.', []),
    },
    'categories': {
        'es': ('¿Para qué sirven las categorías de invitados?', 'Cada invitado elige una en la confirmación (familia de la novia, amigos…). El orden marca la prioridad en la distribución de mesas, y 👑 reserva una categoría para la mesa de honor: entonces no aparece en la confirmación y sientas a esas personas tú mismo.', ['Ir a este paso']),
        'pt': ('Para que servem as categorias de convidados?', 'Cada convidado escolhe uma na confirmação (família da noiva, amigos…). A ordem define a prioridade no mapa de mesas, e 👑 reserva uma categoria para a mesa de honra: ela então não aparece na confirmação, e você acomoda essas pessoas.', ['Ir para esta etapa']),
    },
    'kids': {
        'es': ('¿Cómo gestiono a los niños?', 'En el paso «Niños»: indica si están invitados, hasta qué edad se quedan con sus padres y a partir de qué edad van a la mesa de los niños. Elige al adulto que los vigila: le reservo un sitio en esa mesa y te lo recuerdo mientras no se elija a nadie.', ['Ir a este paso']),
        'pt': ('Como lido com as crianças?', 'Na etapa “Crianças”: diga se estão convidadas, até que idade ficam com os pais e a partir de que idade vão para a mesa das crianças. Escolha o adulto responsável: reservo um lugar para ele nessa mesa e lembro você enquanto ninguém for escolhido.', ['Ir para esta etapa']),
    },
    'langtable': {
        'es': ('¿Por qué preguntar los idiomas de conversación?', 'Si lo activas, la confirmación pregunta a los invitados qué idiomas les gusta hablar. La distribución automática lo usa para sentar juntas a las personas que se entienden.', ['Ir a este paso']),
        'pt': ('Por que perguntar os idiomas de conversa?', 'Se você ativar, a confirmação pergunta aos convidados quais idiomas gostam de falar. A distribuição automática usa isso para acomodar juntas as pessoas que se entendem.', ['Ir para esta etapa']),
    },
    'tables-auto': {
        'es': ('¿Cómo siento a los invitados automáticamente?', 'En la distribución de mesas, toca «↻ Distribuir automáticamente»: indica el número de mesas y de plazas por mesa, añade mesas especiales si hace falta (honor, niños, novios) con sus propias plazas y luego «Iniciar». Mantengo juntas las familias, las categorías y los idiomas.', ['Abrir la distribución de mesas', 'Muéstrame el botón']),
        'pt': ('Como acomodo os convidados automaticamente?', 'No mapa de mesas, toque em “↻ Distribuir automaticamente”: informe o número de mesas e de lugares por mesa, adicione mesas especiais se precisar (honra, crianças, noivos) com seus próprios lugares e depois “Iniciar”. Mantenho juntas as famílias, as categorias e os idiomas.', ['Abrir o mapa de mesas', 'Mostre o botão']),
    },
    'tables-swap': {
        'es': ('¿Cómo cambio a un invitado de sitio?', 'Toca al invitado y luego el asiento donde lo quieres: los dos intercambian el sitio. También puedes hacer una pulsación larga y arrastrar. Para pasar de una mesa a otra, usa ‹ › o desliza el dedo, o «Dos mesas una al lado de otra». «↩ Deshacer» anula la última acción.', ['Abrir la distribución de mesas']),
        'pt': ('Como mudo um convidado de lugar?', 'Toque no convidado e depois no lugar onde quer colocá-lo: os dois trocam de lugar. Você também pode dar um toque longo e arrastar. Para passar de uma mesa a outra, use ‹ › ou deslize o dedo, ou “Duas mesas lado a lado”. “↩ Desfazer” anula a última ação.', ['Abrir o mapa de mesas']),
    },
    'tables-unseated': {
        'es': ('Aún hay invitados sin sitio', 'No hay suficientes plazas. Vuelve a lanzar «↻ Distribuir automáticamente» y toca «Ajustar el número de mesas», o añade una mesa con «+ Mesa». El botón «Sin sitio» muestra quién espera una plaza.', ['Abrir la distribución de mesas']),
        'pt': ('Ainda há convidados sem lugar', 'Não há lugares suficientes. Rode “↻ Distribuir automaticamente” de novo e toque em “Ajustar o número de mesas”, ou adicione uma mesa com “+ Mesa”. O botão “Sem lugar” mostra quem está esperando um lugar.', ['Abrir o mapa de mesas']),
    },
    'tables-names': {
        'es': ('¿Cómo doy un nombre o un versículo a las mesas?', 'Toca «🏷 Nombres de las mesas» para un tema completo (Virtudes y versículos, Ciudades, Flores, Piedras preciosas…), o ✎ en una mesa para escribir su nombre, su cita y su referencia. Se mantienen aunque vuelvas a lanzar la distribución.', ['Muéstrame el botón']),
        'pt': ('Como dou um nome ou um versículo às mesas?', 'Toque em “🏷 Nomes das mesas” para um tema completo (Virtudes e versículos, Cidades, Flores, Pedras preciosas…), ou em ✎ em uma mesa para escrever o nome, a citação e a referência. Eles ficam mesmo se você refizer a distribuição.', ['Mostre o botão']),
    },
    'tables-download': {
        'es': ('¿Cómo descargo o imprimo la distribución de mesas?', 'Toca «⤓ Descargar el plano»: elige el diseño de página (tarjetas por mesa, lista A–Z «Encuentra tu mesa», lista por mesa), el estilo (Jardín, Noche dorada, Minimal) y luego el formato: SVG para la imprenta, PDF A4 para imprimir, PNG para WhatsApp. También puedes personalizar la cabecera.', ['Muéstrame el botón']),
        'pt': ('Como baixo ou imprimo o mapa de mesas?', 'Toque em “⤓ Baixar o mapa”: escolha o layout (cartões por mesa, lista A–Z “Encontre sua mesa”, lista por mesa), o estilo (Jardim, Noite dourada, Minimal) e depois o formato: SVG para a gráfica, PDF A4 para imprimir, PNG para o WhatsApp. Você também pode personalizar o cabeçalho.', ['Mostre o botão']),
    },
    'tables-header': {
        'es': ('¿Cómo edito la cabecera de la distribución de mesas?', 'En «⤓ Descargar el plano», abre «✎ Personalizar la cabecera»: monograma, título, frase, nombres, fecha y lugar. Un campo vacío mantiene el texto automático; un guion «-» oculta la línea.', []),
        'pt': ('Como edito o cabeçalho do mapa de mesas?', 'Em “⤓ Baixar o mapa”, abra “✎ Personalizar o cabeçalho”: monograma, título, frase, nomes, data e local. Um campo vazio mantém o texto automático; um traço “-” oculta a linha.', []),
    },
    'site-enable': {
        'es': ('¿Cómo creo la web de boda?', 'Activa «Web de boda» en el paso «Servicios» (solo bodas) y luego elige el diseño: Botanical Editorial, Modern Romance o Luxe Romantique. La web es opcional: sin ella, el enlace de la invitación lleva directamente a la confirmación.', ['Ir a este paso']),
        'pt': ('Como crio o site de casamento?', 'Ative “Site de casamento” na etapa “Serviços” (só casamentos) e depois escolha o design: Botanical Editorial, Modern Romance ou Luxe Romantique. O site é opcional: sem ele, o link do convite leva direto à confirmação.', ['Ir para esta etapa']),
    },
    'site-template': {
        'es': ('¿Puedo cambiar el diseño de la web?', 'Sí, cuando quieras y sin perder nada: tus textos y fotos siguen igual. Cámbialo en el paso «Diseño del sitio» o en la tarjeta «🌐 Web de la boda» del panel, con «Vista previa» para comparar.', ['Ir a este paso']),
        'pt': ('Posso trocar o design do site?', 'Sim, quando quiser, sem perder nada: seus textos e fotos continuam iguais. Troque na etapa “Design do site” ou no cartão “🌐 Site do casamento” do painel, com “Pré-visualização” para comparar.', ['Ir para esta etapa']),
    },
    'site-background': {
        'es': ('¿Cómo cambio el fondo de la web?', 'En el paso «Fondo del sitio» (o «🎨 Fondo del sitio» en el panel): mantén el del diseño o elige un color, un degradado o una foto. El velo claro u oscuro mantiene el texto legible. Una casilla permite aplicarlo también a la confirmación, al muro y a la lista de regalos.', ['Ir a este paso']),
        'pt': ('Como mudo o fundo do site?', 'Na etapa “Fundo do site” (ou “🎨 Fundo do site” no painel): mantenha o do design ou escolha uma cor, um degradê ou uma foto. O véu claro ou escuro mantém o texto legível. Uma caixa permite aplicá-lo também à confirmação, ao mural e à lista de presentes.', ['Ir para esta etapa']),
    },
    'app-colour': {
        'es': ('No me gusta el marrón, ¿puedo cambiar el color?', 'Sí: toca 🎨 arriba y luego «Color de fondo»: 8 fondos oscuros y 4 claros. Se aplica a tus páginas y a las de tus invitados; el inicio de sesión y el asistente conservan sus colores.', ['Abrir las preferencias']),
        'pt': ('Não gosto do marrom, posso mudar a cor?', 'Sim: toque em 🎨 no alto e depois em “Cor de fundo”: 8 fundos escuros e 4 claros. Vale para as suas páginas e as dos convidados; o login e o assistente mantêm suas cores.', ['Abrir as preferências']),
    },
    'couple': {
        'es': ('¿Cómo presento a los novios y añado una galería?', 'En el paso «Los novios y la galería»: vuestros nombres, unas palabras sobre cada uno en cada idioma, una foto de cada uno y hasta 40 fotos de galería. Estas secciones se muestran con el diseño «Luxe Romantique».', ['Ir a este paso']),
        'pt': ('Como apresento os noivos e adiciono uma galeria?', 'Na etapa “Os noivos e a galeria”: seus nomes, algumas palavras sobre cada um em cada idioma, uma foto de cada e até 40 fotos de galeria. Essas seções aparecem com o design “Luxe Romantique”.', ['Ir para esta etapa']),
    },
    'story': {
        'es': ('¿Cómo contamos nuestra historia?', 'En el paso «Nuestra historia»: añade momentos (cómo os conocisteis, la pedida…) con un título, un texto en cada idioma y una foto si quieres. Puedes reordenarlos y eliminarlos.', ['Ir a este paso']),
        'pt': ('Como contamos nossa história?', 'Na etapa “Nossa história”: adicione momentos (como vocês se conheceram, o pedido…) com um título, um texto em cada idioma e uma foto, se quiser. Você pode reordená-los e excluí-los.', ['Ir para esta etapa']),
    },
    'music': {
        'es': ('¿Cómo elijo la música?', 'En el paso «Música», elige una pista de mi catálogo: suena en la web y en la tarjeta, con botones para escucharla en YouTube o Spotify. Mi equipo gestiona el catálogo; todavía no puedes subir tu propia música.', ['Ir a este paso']),
        'pt': ('Como escolho a música?', 'Na etapa “Música”, escolha uma faixa do meu catálogo: ela toca no site e no convite, com botões para ouvir no YouTube ou no Spotify. Minha equipe cuida do catálogo; ainda não dá para enviar sua própria música.', ['Ir para esta etapa']),
    },
    'wall': {
        'es': ('¿Cómo funciona el muro de deseos?', 'Los invitados escriben allí sus deseos, reaccionan con emojis y envían sus fotos. Se les reconoce gracias al código QR de su tarjeta; sin tarjeta, dan su nombre una vez. Los deseos también aparecen en la pantalla gigante.', ['Abrir el muro']),
        'pt': ('Como funciona o mural de mensagens?', 'Os convidados escrevem ali suas mensagens, reagem com emojis e enviam suas fotos. Eles são reconhecidos pelo QR code do convite; sem convite, informam o nome uma vez. As mensagens também aparecem no telão.', ['Abrir o mural']),
    },
    'telegram': {
        'es': ('¿Cómo recibo las fotos de los invitados en Telegram?', 'En el paso «Fotos en Telegram»: añade el bot de Miel a tu grupo (o como administrador de tu canal) y pega el código que se muestra. Respondo «✅ vinculado» y cada foto enviada desde el muro llega allí en directo. Puedes vincular varios grupos.', ['Ir a este paso']),
        'pt': ('Como recebo as fotos dos convidados no Telegram?', 'Na etapa “Fotos no Telegram”: adicione o bot do Miel ao seu grupo (ou como administrador do seu canal) e cole o código exibido. Respondo “✅ vinculado” e cada foto enviada pelo mural chega lá ao vivo. Você pode vincular vários grupos.', ['Ir para esta etapa']),
    },
    'telegram-fail': {
        'es': ('He pegado el código pero Telegram no responde', 'Comprueba que el bot de Miel es miembro del grupo (o administrador del canal) y que has pegado el código completo. Lo más seguro: usa el botón «➕ Añadir Miel a un grupo», que vincula el grupo solo. Si sigue sin funcionar, crea un «↻ Código nuevo» y vuelve a intentarlo.', ['Ir a este paso']),
        'pt': ('Colei o código, mas o Telegram não responde', 'Confira se o bot do Miel é membro do grupo (ou administrador do canal) e se você colou o código inteiro. O jeito mais seguro: use o botão “➕ Adicionar o Miel a um grupo”, que vincula o grupo sozinho. Se ainda não funcionar, crie um “↻ Novo código” e tente de novo.', ['Ir para esta etapa']),
    },
    'screen': {
        'es': ('¿Cómo muestro el muro en una pantalla gigante?', 'Abre el enlace «📺 Pantalla gigante» en el ordenador o la tele conectados al proyector y pon el navegador en pantalla completa. Muestra los deseos en directo, los momentos destacados y un código QR para que los invitados participen.', ['Abrir la pantalla gigante']),
        'pt': ('Como mostro o mural em um telão?', 'Abra o link “📺 Telão” no computador ou na TV ligados ao projetor e coloque o navegador em tela cheia. Ele mostra as mensagens ao vivo, os momentos especiais e um QR code para os convidados participarem.', ['Abrir o telão']),
    },
    'moments': {
        'es': ('¿Cómo funcionan los momentos destacados?', 'Prepáralos en el paso «Momentos destacados» (título, foto, mensaje o cuenta atrás hasta una hora como medianoche). El gran día, los lanzas desde el panel con «Lanzar ahora»: la cuenta atrás y luego la revelación aparecen a la vez en la pantalla gigante y en los móviles de los invitados.', ['Ir a este paso']),
        'pt': ('Como funcionam os momentos especiais?', 'Prepare-os na etapa “Momentos especiais” (título, foto, mensagem ou contagem regressiva até um horário como meia-noite). No grande dia, você os lança pelo painel com “Lançar agora”: a contagem regressiva e depois a revelação aparecem ao mesmo tempo no telão e nos celulares dos convidados.', ['Ir para esta etapa']),
    },
    'moments-photo': {
        'es': ('¿Por qué dices «foto del momento aún no cargada»?', 'Un momento destacado previsto con foto todavía no la tiene. Añádela en el panel («Añadir la foto»): el aviso desaparece. Si no, te lo recuerdo antes del evento y antes de la hora del momento.', ['Abrir el panel']),
        'pt': ('Por que você diz “foto do momento ainda não carregada”?', 'Um momento especial previsto com foto ainda não tem uma. Adicione no painel (“Adicionar a foto”): o aviso some. Senão, eu lembro você antes do evento e antes do horário do momento.', ['Abrir o painel']),
    },
    'arrivals': {
        'es': ('¿Cómo sé quién ha llegado el gran día?', 'El contador «llegados» de arriba se actualiza en directo. En el panel, en la «Lista de respuestas», también puedes marcar tú mismo a alguien como «llegado». No hay alerta en cada llegada, para no molestarte.', []),
        'pt': ('Como sei quem chegou no grande dia?', 'O contador “chegaram” no alto da tela se atualiza ao vivo. No painel, na “Lista de respostas”, você também pode marcar alguém como “chegou”. Não há alerta a cada chegada, para não incomodar você.', []),
    },
    'map': {
        'es': ('¿Cómo encuentran mis invitados el lugar?', 'La página «🧭 Cómo llegar» muestra los lugares en un mapa, la posición del invitado en directo (si lo permite) y la dirección en línea recta, con la información práctica (aparcamiento, entrada, referencia, contacto) que hayas indicado.', ['Abrir «Cómo llegar»']),
        'pt': ('Como meus convidados encontram o local?', 'A página “🧭 Como chegar” mostra os locais em um mapa, a posição do convidado ao vivo (se ele permitir) e a direção em linha reta, com as informações práticas (estacionamento, entrada, ponto de referência, contato) que você informou.', ['Abrir “Como chegar”']),
    },
    'gifts': {
        'es': ('¿Cómo creo la lista de regalos?', 'Abre «🎁 Regalos»: añade cada regalo (nombre, precio, descripción, enlace, foto) y luego las opciones de entrega. Los invitados reservan desde la confirmación; tú sigues las reservas en la misma página.', ['Abrir los regalos']),
        'pt': ('Como crio a lista de presentes?', 'Abra “🎁 Presentes”: adicione cada presente (nome, preço, descrição, link, foto) e depois as opções de entrega. Os convidados reservam pela confirmação; você acompanha as reservas na mesma página.', ['Abrir os presentes']),
    },
    'alerter': {
        'es': ('¿Para qué sirve el Alerter?', 'Es tu lista de tareas con recordatorios: te escribo 7 días y 1 día antes de cada plazo y el mismo día, te aviso si se supera el presupuesto o si las respuestas tardan, y si falta la foto de un momento. Marca una tarea cuando esté hecha; añade las tuyas con «Añadir un recordatorio».', ['Ir a este paso']),
        'pt': ('Para que serve o Alerter?', 'É sua lista de tarefas com lembretes: escrevo para você 7 dias e 1 dia antes de cada prazo e no próprio dia, aviso se o orçamento for ultrapassado ou se as respostas atrasarem, e se faltar a foto de um momento. Marque uma tarefa quando estiver feita; adicione as suas com “Adicionar um lembrete”.', ['Ir para esta etapa']),
    },
    'budget': {
        'es': ('¿Cómo sigo mi presupuesto?', 'Indica tu presupuesto y tu moneda en el paso «Alerter» y luego escribe el precio junto a cada tarea en el panel. La barra muestra dónde estás, y te aviso al 80 %, al 100 % y si te pasas.', ['Ir a este paso']),
        'pt': ('Como acompanho meu orçamento?', 'Informe seu orçamento e sua moeda na etapa “Alerter” e depois escreva o preço ao lado de cada tarefa no painel. A barra mostra onde você está, e eu aviso em 80 %, em 100 % e se passar.', ['Ir para esta etapa']),
    },
    'team': {
        'es': ('¿Cómo encargo tareas a alguien?', 'En el paso «Equipo»: crea un rol (lo que hay que hacer) y luego añade a la persona con su título, su correo y/o su número de WhatsApp. Solo recibe los recordatorios de sus tareas, sin acceso al sitio. Para WhatsApp, marca su consentimiento.', ['Ir a este paso']),
        'pt': ('Como passo tarefas para alguém?', 'Na etapa “Equipe”: crie uma função (o que precisa ser feito) e depois adicione a pessoa com seu título, e-mail e/ou número de WhatsApp. Ela só recebe os lembretes das suas tarefas, sem acesso ao site. Para o WhatsApp, marque o consentimento dela.', ['Ir para esta etapa']),
    },
    'reminders-missing': {
        'es': ('No recibo los recordatorios', 'Revisa primero tu correo no deseado. Los recordatorios salen 7 días y 1 día antes del plazo y el mismo día, solo para las tareas activas sin marcar. Para los delegados, revisa su correo o su número, y su consentimiento de WhatsApp.', []),
        'pt': ('Não estou recebendo os lembretes', 'Confira primeiro a pasta de spam. Os lembretes saem 7 dias e 1 dia antes do prazo e no próprio dia, só para tarefas ativas não marcadas. Para os delegados, confira o e-mail ou o número deles e o consentimento do WhatsApp.', []),
    },
    'password-forgot': {
        'es': ('He olvidado mi contraseña', 'En la página de inicio de sesión, toca «¿Olvidaste tu contraseña?» e indica tu correo: recibirás un enlace para elegir una nueva. Revisa también el correo no deseado.', ['Restablecer mi contraseña']),
        'pt': ('Esqueci minha senha', 'Na página de login, toque em “Esqueceu a senha?” e informe seu e-mail: você vai receber um link para escolher uma nova. Confira também a pasta de spam.', ['Redefinir minha senha']),
    },
    'account-change': {
        'es': ('¿Cómo cambio mi correo o elimino mi cuenta?', 'Todavía no puedo hacerlo yo mismo: llegará una página «Mi cuenta». Mientras tanto, pídeselo a mi equipo y lo hará por ti.', []),
        'pt': ('Como mudo meu e-mail ou excluo minha conta?', 'Ainda não consigo fazer isso sozinho: uma página “Minha conta” está chegando. Enquanto isso, peça à minha equipe, que faz isso para você.', []),
    },
    'several-events': {
        'es': ('¿Puedo organizar varios eventos?', 'Sí: en la página de inicio «Mis eventos», crea un evento nuevo. Para cada uno guardo sus propios pasos, invitados, enlaces y ajustes.', ['Mis eventos']),
        'pt': ('Posso organizar vários eventos?', 'Sim: na página inicial “Meus eventos”, crie um novo evento. Para cada um, guardo suas próprias etapas, convidados, links e configurações.', ['Meus eventos']),
    },
    'privacy': {
        'es': ('¿Qué pasa con los datos de mis invitados?', 'Nunca comparto a sabiendas tus datos ni los de tus invitados con terceros: solo sirven para organizar tu evento. La posición de un invitado en «Cómo llegar» se queda en su teléfono; tú solo ves cuántos han llegado.', []),
        'pt': ('O que acontece com os dados dos meus convidados?', 'Nunca compartilho intencionalmente seus dados ou os dos seus convidados com terceiros: eles só servem para organizar seu evento. A posição de um convidado em “Como chegar” fica no celular dele; você só vê quantos chegaram.', []),
    },
    'price': {
        'es': ('¿Cuánto cuesta Miel?', 'Empiezas con una prueba gratuita de 5 días, hasta 5 invitados. Después, un plan que se paga una sola vez por evento, sin suscripción: Fiesta 6,90 €, Gran fiesta 14,90 €, Boda Esencial 49 €, Boda Completa 119 €, Empresa 49 € sin IVA. Durante la prueba, todos los planes cuestan un 20 % menos. Los invitados nunca pagan.', []),
        'pt': ('Quanto custa o Miel?', 'Você começa com um teste grátis de 5 dias, até 5 convidados. Depois, um plano pago uma única vez por evento, sem assinatura: Festa 6,90 €, Festa grande 14,90 €, Casamento Essencial 49 €, Casamento Completo 119 €, Empresas 49 € sem impostos. Durante o teste, todos os planos custam 20 % a menos. Os convidados nunca pagam.', []),
    },
    'payment': {
        'es': ('¿Cómo pago?', 'El pago en línea llegará pronto. Mientras tanto, elige tu plan en «💎 Ver las ofertas»: tu solicitud queda registrada, el equipo de Miel se pone en contacto contigo para el pago y el plan se activa en cuanto se confirma.', []),
        'pt': ('Como pago?', 'O pagamento on-line chega em breve. Enquanto isso, escolha seu plano em “💎 Ver as ofertas”: sua solicitação é registrada, a equipe Miel entra em contato sobre o pagamento e o plano é ativado assim que for confirmado.', []),
    },
    'slow': {
        'es': ('Algo no funciona', 'Recarga la página: tu trabajo está guardado. Comprueba tu conexión a internet; funciono mejor en un navegador actualizado (Chrome, Safari, Edge, Firefox). Si el problema continúa, descríbelo aquí con tus palabras: guardo tu pregunta para que mi equipo lo corrija.', []),
        'pt': ('Algo não está funcionando', 'Recarregue a página: seu trabalho está salvo. Confira sua conexão com a internet; funciono melhor em um navegador atualizado (Chrome, Safari, Edge, Firefox). Se o problema continuar, descreva aqui com suas palavras: guardo sua pergunta para minha equipe corrigir.', []),
    },
    'phone': {
        'es': ('¿Funciona Miel en el móvil?', 'Sí, todo funciona en móvil, tableta y ordenador, distribución de mesas incluida. No hay nada que instalar: basta un navegador. Consejo: añádeme a tu pantalla de inicio desde el menú del navegador.', []),
        'pt': ('O Miel funciona no celular?', 'Sim, tudo funciona no celular, no tablet e no computador, mapa de mesas incluído. Não há nada para instalar: basta um navegador. Dica: me adicione à tela inicial pelo menu do navegador.', []),
    },
    'human': {
        'es': ('¿Puedo hablar con alguien?', 'Soy Miel, y soy yo quien te guía en la plataforma. Si no sé la respuesta, escribe aquí tu pregunta: la guardo y mi equipo añadirá la respuesta. Para un problema de cuenta, mi equipo también puede ayudarte directamente.', []),
        'pt': ('Posso falar com alguém?', 'Eu sou o Miel, e sou eu que guio você na plataforma. Se eu não souber a resposta, escreva sua pergunta aqui: eu guardo, e minha equipe vai adicionar a resposta. Para um problema de conta, minha equipe também pode ajudar diretamente.', []),
    },
}

# Mots-clés supplémentaires (formes courantes des questions en espagnol et en portugais)
KW_ES_PT = {
    "price": "precio precios cuesta cuanto gratis tarifa preco precos custa quanto gratis valor",
    "payment": "pagar pago pagamento",
    "password-forgot": "contrasena olvidado olvide senha esqueci",
    "phone": "movil celular telefono tableta tablet",
    "bot-reopen": "reabrir asistente desaparecido assistente sumiu",
    "ui-language": "idioma cambiar idioma mudar idioma espanol portugues",
    "tables-auto": "automatico mesas sentar distribucion automatica acomodar mapa",
    "gifts": "regalo regalos presente presentes",
    "photos": "foto fotos imagen imagem",
    "wall": "muro deseos mural mensagens",
    "screen": "pantalla gigante telao",
}
