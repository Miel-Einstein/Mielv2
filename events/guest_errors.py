"""Messages d'erreur renvoyés aux invités (RSVP, mur des vœux, cadeaux), dans la langue de leur page.

La langue vient, dans l'ordre : du champ « lang » envoyé, de ?lang=, du cookie de la page invité (miel_lang),
puis de la première langue de l'événement. Elle doit faire partie des langues de l'événement.
"""
import json

from django.http import JsonResponse

# Clé = texte français ; ordre : en, it, ln, zh, sw, ja, es, pt
_ROWS = {
    "Le prénom est obligatoire": (
        "First name is required", "Il nome è obbligatorio", "Kombo ya liboso esengeli", "名字为必填项",
        "Jina la kwanza linahitajika", "名前は必須です", "El nombre es obligatorio", "O nome é obrigatório"),
    "Les réponses sont fermées pour le moment. Prévenez l'organisateur.": (
        "Responses are closed for now. Please let the organiser know.",
        "Le risposte sono chiuse per il momento. Avvisate l'organizzatore.",
        "Biyano ekangami mpo na sikoyo. Yebisa mobongisi ya fɛti.",
        "暂时无法回复。请告知活动策划者。",
        "Majibu yamefungwa kwa sasa. Tafadhali mjulishe mratibu.",
        "現在、回答は受け付けていません。主催者にお知らせください。",
        "Las respuestas están cerradas por ahora. Avisa al organizador.",
        "As respostas estão fechadas por enquanto. Avise o organizador."),
    "Il n'y a plus de place pour le moment. Prévenez l'organisateur : il peut en ajouter.": (
        "There are no places left for now. Please let the organiser know: they can add more.",
        "Non ci sono più posti per il momento. Avvisate l'organizzatore: può aggiungerne.",
        "Esika etikali te mpo na sikoyo. Yebisa mobongisi ya fɛti : akoki kobakisa.",
        "目前已没有名额。请告知活动策划者，他可以增加名额。",
        "Hakuna nafasi iliyobaki kwa sasa. Mjulishe mratibu: anaweza kuongeza.",
        "現在、空きがありません。主催者にお知らせください。枠を追加できます。",
        "No quedan plazas por ahora. Avisa al organizador: puede añadir más.",
        "Não há mais vagas por enquanto. Avise o organizador: ele pode adicionar mais."),
    "Indiquez votre prénom et votre nom": (
        "Please enter your first and last name", "Indicate il vostro nome e cognome", "Koma kombo na yo mpe post-nom na yo",
        "请填写您的名字和姓氏", "Andika jina lako la kwanza na la ukoo", "姓と名を入力してください",
        "Indica tu nombre y apellido", "Informe seu nome e sobrenome"),
    "Dites-nous d'abord qui vous êtes": (
        "Tell us who you are first", "Diteci prima chi siete", "Yebisa biso liboso yo nani",
        "请先告诉我们您是谁", "Kwanza tuambie wewe ni nani", "まずお名前を教えてください",
        "Dinos primero quién eres", "Diga primeiro quem você é"),
    "Le message est vide": (
        "The message is empty", "Il messaggio è vuoto", "Nsango ezali mpamba",
        "消息为空", "Ujumbe ni mtupu", "メッセージが空です",
        "El mensaje está vacío", "A mensagem está vazia"),
    "Vous ne pouvez supprimer que vos propres vœux": (
        "You can only delete your own wishes", "Potete eliminare solo i vostri auguri", "Okoki kolongola kaka bilaka na yo moko",
        "您只能删除自己的祝福", "Unaweza kufuta salamu zako tu", "削除できるのはご自身のメッセージだけです",
        "Solo puedes eliminar tus propios deseos", "Você só pode excluir suas próprias mensagens"),
    "Invité inconnu": (
        "Unknown guest", "Invitato sconosciuto", "Moyangami oyo ayebani te",
        "未知的宾客", "Mgeni asiyejulikana", "不明なゲストです",
        "Invitado desconocido", "Convidado desconhecido"),
    "Aucun fichier": (
        "No file", "Nessun file", "Fisyé ezali te",
        "没有文件", "Hakuna faili", "ファイルがありません",
        "Ningún archivo", "Nenhum arquivo"),
    "Fichier trop lourd (15 Mo maximum)": (
        "File too large (15 MB maximum)", "File troppo pesante (massimo 15 MB)", "Fisyé ezali monene mingi (15 Mo koleka te)",
        "文件过大（最大 15 MB）", "Faili ni kubwa mno (MB 15 zaidi)", "ファイルが大きすぎます（最大 15 MB）",
        "Archivo demasiado grande (15 MB como máximo)", "Arquivo grande demais (15 MB no máximo)"),
    "Aucun groupe Telegram n'est encore relié à cet événement": (
        "No Telegram group is linked to this event yet", "Nessun gruppo Telegram è ancora collegato a questo evento",
        "Lisanga moko ya Telegram ekangami naino te na fɛti oyo", "此活动尚未关联 Telegram 群组",
        "Bado hakuna kikundi cha Telegram kilichounganishwa na tukio hili", "このイベントにはまだ Telegram グループが連携されていません",
        "Aún no hay ningún grupo de Telegram vinculado a este evento", "Nenhum grupo do Telegram está vinculado a este evento ainda"),
    "L'envoi vers Telegram a échoué, réessayez dans un instant": (
        "Sending to Telegram failed, please try again in a moment", "L'invio a Telegram non è riuscito, riprovate tra un attimo",
        "Kotinda na Telegram elongi te, meka lisusu mwa moke", "发送到 Telegram 失败，请稍后再试",
        "Kutuma kwenye Telegram kumeshindikana, jaribu tena baada ya muda mfupi", "Telegram への送信に失敗しました。少し待ってからもう一度お試しください",
        "El envío a Telegram ha fallado, inténtalo de nuevo en un momento", "O envio para o Telegram falhou, tente de novo em instantes"),
    "Indiquez votre nom": (
        "Please enter your name", "Indicate il vostro nome", "Koma kombo na yo",
        "请填写您的姓名", "Andika jina lako", "お名前を入力してください",
        "Indica tu nombre", "Informe seu nome"),
    "Ce cadeau n'est plus disponible en cette quantité": (
        "This gift is no longer available in that quantity", "Questo regalo non è più disponibile in questa quantità",
        "Likabo oyo ezali lisusu te na motango wana", "该礼物已没有这么多数量",
        "Zawadi hii haipatikani tena kwa idadi hiyo", "このギフトはその数量ではもうご用意できません",
        "Este regalo ya no está disponible en esa cantidad", "Este presente não está mais disponível nessa quantidade"),
}
_ORDER = ("en", "it", "ln", "zh", "sw", "ja", "es", "pt")
ERRORS = {fr: dict(zip(_ORDER, tr)) for fr, tr in _ROWS.items()}
COOKIE = "miel_lang"  # cookie posé par les pages invités (events/views.py)


def _body(request):
    try:
        if request.content_type and request.content_type.startswith("application/json"):
            d = json.loads(request.body or b"{}")
            return d if isinstance(d, dict) else {}
        return request.POST
    except Exception:  # corps déjà lu (envoi de fichier) ou illisible
        return {}


def guest_lang(request, event, data=None):
    langs = event.languages or ["fr"]
    data = data if data is not None else _body(request)
    for cand in ((data or {}).get("lang"), request.GET.get("lang"), request.COOKIES.get(COOKIE)):
        if isinstance(cand, str) and cand[:2] in langs:
            return cand[:2]
    return langs[0]


def tr(text, lang):
    return ERRORS.get(text, {}).get(lang) or text


def guest_err(request, event, text, status=400, data=None):
    return JsonResponse({"error": tr(text, guest_lang(request, event, data))}, status=status)
