"""Miel Academy en español. Misma estructura y orden que events/academy_content.py (respuestas del cuestionario en el mismo orden)."""
# flake8: noqa
M = {
    "decouvrir": {
        "title": "Descubrir Miel y su asistente",
        "text": [
            "Miel es un sitio web interactivo que guía al organizador en cada paso de su evento: boda, cumpleaños, bautizo, cena o evento de empresa.",
            "Todo empieza con «✨ Nuevo evento». Después, el asistente hace las preguntas una a una: tipo, nombre, fecha, lugares, idiomas, servicios. El botón Pausa guarda el punto exacto y el botón Menú permite volver a cualquier parte.",
            "Los servicios se eligen por evento: tarjeta de invitación y confirmación, lista de regalos, distribución de mesas, Alerter, muro de deseos, momentos destacados y web de boda. Puedes añadirlos o quitarlos en cualquier momento.",
            "El panel lo reúne todo: respuestas, personas confirmadas, llegadas el gran día, presupuesto, enlaces para compartir. Para un profesional, es la pantalla que se enseña al cliente en las reuniones.",
        ],
        "exercise": "Crea un evento de prueba (por ejemplo «Boda demo»), avanza en el asistente hasta los servicios, pon pausa y luego retoma desde el menú.",
        "quiz": [
            {"q": "¿Cómo te guía el asistente para crear un evento?", "a": ["Con un único formulario largo", "Con preguntas una a una, que se pueden pausar", "Hay que rellenarlo todo desde la administración"]},
            {"q": "¿Qué hace el botón Pausa del asistente?", "a": ["Borra las respuestas", "Guarda el punto exacto para retomar más tarde", "Envía la invitación"]},
            {"q": "Los servicios de un evento…", "a": ["se eligen de una vez por todas", "se eligen por evento y se pueden cambiar en cualquier momento", "son los mismos para todos los eventos"]},
            {"q": "¿Dónde ves de un vistazo las respuestas, el presupuesto y las llegadas?", "a": ["En el panel", "Solo en los correos", "En la pantalla gigante"]},
            {"q": "Miel sirve para organizar…", "a": ["solo bodas", "bodas, cumpleaños, bautizos, cenas y eventos de empresa", "solo eventos de empresa"]},
        ],
    },
    "invitations": {
        "title": "Invitaciones, confirmación y accesibilidad",
        "text": [
            "La tarjeta de invitación tiene varios modelos (Botánico, Moderno, Rosa romántico, Minimal escandinavo, Lujo dorado). La foto se encuadra con un punto de enfoque y un zoom, para un resultado nítido tanto en el móvil como en PDF.",
            "Cada invitado recibe un enlace. Responde (confirmación) en su idioma: Miel ofrece nueve idiomas, entre ellos el lingala, el suajili, el chino y el japonés. Sus acompañantes y sus hijos se cuentan aparte.",
            "El organizador elige qué necesidades preguntar: audición (y lengua de signos), movilidad, vista, alimentación, otras. Esta información sirve después para la distribución de mesas y para el gran día.",
            "Consejo profesional: comprueba con el cliente el idioma principal de cada familia antes del envío y prueba tú mismo el enlace en un móvil.",
        ],
        "exercise": "En tu evento de prueba, elige un modelo de tarjeta, encuadra la foto, añade un segundo idioma y luego responde tú mismo a la confirmación desde un móvil.",
        "quiz": [
            {"q": "¿Cuántos idiomas ofrece Miel a los invitados?", "a": ["2", "9", "12"]},
            {"q": "¿Quién elige las necesidades de accesibilidad que se preguntan en la confirmación?", "a": ["El organizador", "Cada invitado al azar", "Nadie, siempre se preguntan todas"]},
            {"q": "¿Para qué sirven las necesidades indicadas por los invitados?", "a": ["Para nada, solo se guardan", "Para la distribución de mesas y la organización del gran día", "Para calcular el precio"]},
            {"q": "¿Cómo se ajusta la foto de la tarjeta?", "a": ["Con un punto de enfoque y un zoom", "Hay que editarla en otro sitio", "No se puede"]},
            {"q": "Antes de enviar las invitaciones de un cliente, un profesional debe…", "a": ["enviar sin probar", "probar el enlace en un móvil y revisar los idiomas", "imprimir todas las tarjetas"]},
        ],
    },
    "tables": {
        "title": "Invitados y distribución de mesas",
        "text": [
            "Las categorías (familia, amigos, compañeros…) sirven para agrupar a los invitados. Las mesas de honor se gestionan aparte.",
            "La distribución automática propone un plano que tiene en cuenta las categorías, los idiomas de conversación, los niños (con sus padres por debajo de una edad elegida, o en la mesa de los niños) y las necesidades (movilidad cerca de la entrada, audición cerca del escenario).",
            "Después puedes mover a cada persona a mano. El plano se exporta en PDF A4 o en cartel SVG grande para la imprenta.",
            "Consejo profesional: haz que el cliente valide el plano dos semanas antes y luego congélalo; las respuestas tardías se sientan a mano.",
        ],
        "exercise": "Añade tres categorías y una decena de invitados de prueba, lanza la distribución automática y luego mueve a dos personas a mano.",
        "quiz": [
            {"q": "La distribución automática tiene en cuenta…", "a": ["solo el orden de llegada de las respuestas", "las categorías, los idiomas, los niños y las necesidades", "el nombre de los invitados"]},
            {"q": "Después de la distribución automática, ¿se puede mover a una persona?", "a": ["Sí, a mano", "No, hay que empezar de nuevo", "Solo desde la administración"]},
            {"q": "¿Dónde sentar en primer lugar a un invitado con movilidad reducida?", "a": ["Al fondo del salón", "Cerca de la entrada y de los pasillos", "Da igual"]},
            {"q": "¿Qué formatos de impresión existen para el plano?", "a": ["PDF A4 y cartel SVG grande", "Solo una captura de pantalla", "Word"]},
            {"q": "¿Cuándo debe validar el plano el cliente?", "a": ["El mismo día", "Unas dos semanas antes, y luego se congela", "Nunca"]},
        ],
    },
    "alerter": {
        "title": "Alerter: tareas, recordatorios, presupuesto y delegados",
        "text": [
            "El Alerter es la lista de tareas. Cada tarea tiene una fecha y una hora editables; mientras no las cambies, Miel las recalcula solo a partir de la fecha del evento («↺ volver a automático»).",
            "Para cada tarea eliges cuándo salen los recordatorios: 1 semana, 3 días, 1 día, 3 h, 1 h antes o a la hora exacta. Los recordatorios llegan por correo, en Miel (campana y asistente) y por Telegram si la cuenta está vinculada.",
            "Los roles permiten delegar: testigo, catering, DJ… Cada delegado recibe sus propios recordatorios.",
            "El presupuesto sigue los gastos por partida; Miel avisa al 80 % y por encima del 100 %.",
        ],
        "exercise": "Crea una tarea «Confirmar el catering», cambia su fecha, elige dos momentos de recordatorio y luego delégala a un rol «Catering».",
        "quiz": [
            {"q": "¿Qué pasa con una tarea cuya fecha no has cambiado?", "a": ["Se queda fija", "Miel la recalcula a partir de la fecha del evento", "Se borra"]},
            {"q": "¿Cómo llegan los recordatorios?", "a": ["Correo, Miel (campana y asistente) y Telegram si está vinculado", "Solo por correo postal", "Solo por SMS"]},
            {"q": "¿Qué hace el botón «↺ volver a automático»?", "a": ["Borrar la tarea", "Dejar que Miel vuelva a calcular la fecha", "Cambiar el idioma"]},
            {"q": "¿Para qué sirven los roles?", "a": ["Para delegar tareas con sus propios recordatorios", "Para cambiar los colores", "Para bloquear invitados"]},
            {"q": "¿Cuándo avisa Miel del presupuesto?", "a": ["Nunca", "Al 80 % y por encima del 100 %", "Solo al 10 %"]},
        ],
    },
    "jour-j": {
        "title": "El gran día: muro, momentos destacados, pantalla gigante, directo",
        "text": [
            "El muro de deseos recibe los mensajes de los invitados; las fotos y vídeos van directamente al grupo de Telegram del evento.",
            "Los momentos destacados (revelación con cuenta atrás y foto, mensaje sorpresa, cuenta atrás hasta una hora) aparecen a la vez en los móviles y en la pantalla gigante.",
            "La pantalla gigante muestra los deseos en directo, con subtítulos, visuales musicales y el botón «🎶 Poner la música» para reproducir la canción elegida.",
            "El directo de vídeo (YouTube, Vimeo o Facebook) permite a los invitados ausentes seguir la ceremonia desde el sitio y el muro; la pantalla gigante también puede mostrarlo.",
            "Consejo profesional: prueba la pantalla gigante y el sonido en el salón la víspera, con el cable real y la conexión real.",
        ],
        "exercise": "Abre la pantalla gigante de tu evento de prueba, publica un deseo desde tu móvil, prepara un momento destacado «mensaje sorpresa» y lánzalo.",
        "quiz": [
            {"q": "¿Adónde van las fotos y vídeos enviados por los invitados?", "a": ["Al grupo de Telegram del evento", "Se pierden", "A un correo para cada invitado"]},
            {"q": "¿Dónde se muestran los momentos destacados?", "a": ["Solo en la administración", "A la vez en los móviles y en la pantalla gigante", "Solo en papel"]},
            {"q": "¿Por qué hay que pulsar «🎶 Poner la música»?", "a": ["Los navegadores exigen un gesto antes de reproducir sonido", "Para pagar la música", "Para grabarla"]},
            {"q": "¿Qué enlaces de directo de vídeo acepta Miel?", "a": ["Cualquier sitio web", "YouTube, Vimeo o Facebook", "Solo archivos MP4"]},
            {"q": "¿Cuándo hay que probar la pantalla gigante?", "a": ["Nunca, siempre funciona", "La víspera, en el salón, con el equipo real", "Después del evento"]},
        ],
    },
    "pro": {
        "title": "Trabajar como profesional con Miel",
        "text": [
            "Miel Pro reúne todos tus eventos en un panel. El cupo cuenta los eventos activos al mismo tiempo (Pro 5 o Pro 12): un evento pasado libera su plaza.",
            "Tu logotipo aparece en las invitaciones y el sitio de tus clientes. El enlace de «acceso del cliente» permite al cliente seguir su evento (respuestas, personas confirmadas, tareas) sin cuenta y sin poder romper nada.",
            "Para los particulares, Miel empieza con una prueba gratuita de 5 días para 5 personas; los planes se pagan una sola vez por evento, sin suscripción. Los invitados nunca pagan.",
            "El certificado «Socio Miel certificado» es válido 2 años. Certifica el uso de la herramienta Miel y no es un título oficial: preséntalo así a tus clientes.",
        ],
        "exercise": "Abre tu espacio Pro, añade tu logotipo, pasa tu evento de prueba a Pro y crea su enlace de acceso del cliente; abre ese enlace en una ventana privada.",
        "quiz": [
            {"q": "¿Qué cuenta el cupo de Miel Pro?", "a": ["El número total de eventos de siempre", "Los eventos activos al mismo tiempo", "El número de invitados"]},
            {"q": "¿Qué permite el enlace de acceso del cliente?", "a": ["Seguir el evento sin cuenta, en solo lectura", "Borrar el evento", "Cambiar el plan"]},
            {"q": "¿Pagan algo los invitados?", "a": ["Sí, 1 € cada uno", "Nunca", "Solo por la confirmación"]},
            {"q": "¿Cómo presentar el certificado Miel a un cliente?", "a": ["Como un título oficial del Estado", "Como una certificación de la herramienta Miel, válida 2 años", "Como una licencia de agencia de viajes"]},
            {"q": "¿Cuánto dura la prueba gratuita para un particular?", "a": ["5 días, para 5 personas", "1 año", "No hay prueba"]},
        ],
    },
}
