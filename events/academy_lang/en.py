"""Miel Academy in English. Same structure and order as events/academy_content.py (quiz answers in the same order)."""
# flake8: noqa
M = {
    "decouvrir": {
        "title": "Discover Miel and its assistant",
        "text": [
            "Miel is an interactive website that guides the organiser through every step of their event: wedding, birthday, christening, dinner or corporate event.",
            "Everything starts with “✨ New event”. The assistant then asks the questions one by one: type, name, date, venues, languages, services. The Pause button keeps your exact place, and the Menu button takes you back to any part.",
            "Services are chosen per event: invitation card and RSVP, gift list, seating plan, Alerter, wish wall, highlights and wedding website. You can add or remove them at any time.",
            "The dashboard brings everything together: responses, confirmed people, arrivals on the day, budget, links to share. For a professional, it's the screen to show the client during meetings.",
        ],
        "exercise": "Create a test event (for example “Demo wedding”), go through the assistant up to the services, pause, then resume from the menu.",
        "quiz": [
            {"q": "How does the assistant guide you through creating an event?", "a": ["With one long form", "With questions one by one, which you can pause", "You have to fill everything in from the admin"]},
            {"q": "What does the assistant's Pause button do?", "a": ["It deletes the answers", "It keeps your exact place so you can resume later", "It sends the invitation"]},
            {"q": "An event's services…", "a": ["are chosen once and for all", "are chosen per event and can be changed at any time", "are the same for every event"]},
            {"q": "Where can you see responses, budget and arrivals at a glance?", "a": ["In the dashboard", "Only in the e-mails", "On the big screen"]},
            {"q": "Miel is used to organise…", "a": ["only weddings", "weddings, birthdays, christenings, dinners and corporate events", "only corporate events"]},
        ],
    },
    "invitations": {
        "title": "Invitations, RSVP and accessibility",
        "text": [
            "The invitation card comes in several templates (Botanical, Modern, Romantic pink, Scandinavian minimal, Golden luxury). The photo is framed with a focus point and a zoom, for a sharp result on a phone as well as in PDF.",
            "Each guest receives a link. They respond (RSVP) in their own language: Miel offers seven languages, including Lingala, Swahili, Chinese and Japanese. Their companions and children are counted separately.",
            "The organiser chooses which needs to ask about: hearing (and sign language), mobility, sight, diet, other. This information is then used for the seating plan and on the day.",
            "Pro tip: check the main language of each family with the client before sending, and test the link yourself on a phone.",
        ],
        "exercise": "In your demo event, choose a card template, frame the photo, add a second language, then answer the RSVP yourself from a phone.",
        "quiz": [
            {"q": "How many languages does Miel offer guests?", "a": ["2", "7", "12"]},
            {"q": "Who chooses which accessibility needs are asked in the RSVP?", "a": ["The organiser", "Each guest at random", "Nobody, they are always all asked"]},
            {"q": "What are the needs given by guests used for?", "a": ["Nothing, they are just stored", "The seating plan and organising the day", "Calculating the price"]},
            {"q": "How do you adjust the card's photo?", "a": ["With a focus point and a zoom", "You have to edit it elsewhere", "You can't"]},
            {"q": "Before sending a client's invitations, a professional should…", "a": ["send without testing", "test the link on a phone and check the languages", "print all the cards"]},
        ],
    },
    "tables": {
        "title": "Guests and seating plan",
        "text": [
            "Categories (family, friends, colleagues…) help group guests together. Top tables are managed separately.",
            "Automatic seating suggests a plan that takes into account categories, conversation languages, children (with their parents below a chosen age, or at the children's table) and needs (mobility near the entrance, hearing near the stage).",
            "You can then move each person by hand. The plan can be exported as an A4 PDF or as a large SVG poster for the printer.",
            "Pro tip: have the client approve the plan two weeks before, then freeze it; late responses are seated by hand.",
        ],
        "exercise": "Add three categories and about ten test guests, run automatic seating, then move two people by hand.",
        "quiz": [
            {"q": "Automatic seating takes into account…", "a": ["only the order in which responses arrived", "categories, languages, children and needs", "the guests' first names"]},
            {"q": "After automatic seating, can you move a person?", "a": ["Yes, by hand", "No, you have to start again", "Only from the admin"]},
            {"q": "Where should a guest with reduced mobility be seated first?", "a": ["At the back of the room", "Near the entrance and walkways", "It doesn't matter"]},
            {"q": "Which print formats exist for the plan?", "a": ["A4 PDF and large SVG poster", "Only a screenshot", "Word"]},
            {"q": "When should the client approve the plan?", "a": ["On the day itself", "About two weeks before, then freeze it", "Never"]},
        ],
    },
    "alerter": {
        "title": "Alerter: tasks, reminders, budget and delegates",
        "text": [
            "Alerter is the to-do list. Each task has an editable date and time; as long as you don't change it, Miel recalculates it automatically from the event date (“↺ back to automatic”).",
            "For each task, you choose when the reminders go out: 1 week, 3 days, 1 day, 3 h, 1 h before, or on time. Reminders arrive by e-mail, in Miel (bell and assistant) and on Telegram if the account is linked.",
            "Roles let you delegate: best man, caterer, DJ… Each delegate gets their own reminders.",
            "The budget tracks spending by item; Miel warns you at 80 % and above 100 %.",
        ],
        "exercise": "Create a task “Confirm the caterer”, change its date, choose two reminder times, then delegate it to a “Caterer” role.",
        "quiz": [
            {"q": "What happens to a task whose date you haven't changed?", "a": ["It stays fixed", "Miel recalculates it from the event date", "It is deleted"]},
            {"q": "How do reminders arrive?", "a": ["E-mail, Miel (bell and assistant) and Telegram if linked", "Only by post", "Only by SMS"]},
            {"q": "What does the “↺ back to automatic” button do?", "a": ["Delete the task", "Let Miel calculate the date again", "Change the language"]},
            {"q": "What are roles for?", "a": ["Delegating tasks with their own reminders", "Changing the colours", "Blocking guests"]},
            {"q": "When does Miel warn you about the budget?", "a": ["Never", "At 80 % and above 100 %", "Only at 10 %"]},
        ],
    },
    "jour-j": {
        "title": "The big day: wall, highlights, big screen, live",
        "text": [
            "The wish wall receives the guests' messages; photos and videos go straight to the event's Telegram group.",
            "Highlights (a reveal with countdown and photo, a surprise message, a countdown to a set time) appear at the same time on phones and on the big screen.",
            "The big screen shows wishes live, with subtitles, music visuals and the “🎶 Play the music” button to play the chosen song.",
            "The live video (YouTube, Vimeo or Facebook) lets absent guests follow the ceremony from the website and the wall; the big screen can show it too.",
            "Pro tip: test the big screen and the sound in the venue the day before, with the real cable and the real connection.",
        ],
        "exercise": "Open your demo event's big screen, post a wish from your phone, prepare a “surprise message” highlight and launch it.",
        "quiz": [
            {"q": "Where do the photos and videos sent by guests go?", "a": ["To the event's Telegram group", "They are lost", "In an e-mail to each guest"]},
            {"q": "Where are highlights displayed?", "a": ["Only in the admin", "At the same time on phones and the big screen", "Only on paper"]},
            {"q": "Why do you have to press “🎶 Play the music”?", "a": ["Browsers require a gesture before playing sound", "To pay for the music", "To record it"]},
            {"q": "Which live video links does Miel accept?", "a": ["Any website", "YouTube, Vimeo or Facebook", "Only MP4 files"]},
            {"q": "When should you test the big screen?", "a": ["Never, it always works", "The day before, in the venue, with the real equipment", "After the event"]},
        ],
    },
    "pro": {
        "title": "Working as a pro with Miel",
        "text": [
            "Miel Pro brings all your events together in one dashboard. The quota counts the events active at the same time (Pro 5 or Pro 12): a past event frees up its place.",
            "Your logo appears on your clients' invitations and website. The “client access” link lets the client follow their event (responses, confirmed people, tasks) without an account and without being able to break anything.",
            "For individuals, Miel starts with a free 5-day trial for 5 people; plans are paid only once per event, with no subscription. Guests never pay.",
            "The “Certified Miel Partner” certificate is valid for 2 years. It certifies use of the Miel tool and is not an official diploma: present it that way to your clients.",
        ],
        "exercise": "Open your Pro space, add your logo, move your demo event to Pro and create its client access link; open that link in a private window.",
        "quiz": [
            {"q": "What does the Miel Pro quota count?", "a": ["The total number of events ever", "The events active at the same time", "The number of guests"]},
            {"q": "What does the client access link allow?", "a": ["Following the event without an account, read-only", "Deleting the event", "Changing the plan"]},
            {"q": "Do guests pay anything?", "a": ["Yes, €1 each", "Never", "Only for the RSVP"]},
            {"q": "How should you present the Miel certificate to a client?", "a": ["As a state diploma", "As a certification of the Miel tool, valid for 2 years", "As a travel agency licence"]},
            {"q": "How long is the free trial for an individual?", "a": ["5 days, for 5 people", "1 year", "There is no trial"]},
        ],
    },
}
