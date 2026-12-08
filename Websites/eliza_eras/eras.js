const SHARED_REFLECTIONS = {
  am: "are",
  are: "am",
  was: "were",
  were: "was",
  i: "you",
  me: "you",
  my: "your",
  myself: "yourself",
  you: "I",
  your: "my",
  yourself: "myself",
  "i've": "you've",
  "i'll": "you'll",
  "i'm": "you're",
  "you're": "I'm"
};

export const BASE_SYNONYMS = {
  mom: "mother",
  mommy: "mother",
  dad: "father",
  daddy: "father",
  parents: "family",
  cant: "cannot",
  "can't": "cannot",
  dont: "do not",
  "don't": "do not",
  wont: "will not",
  "won't": "will not",
  im: "i am",
  "i'm": "i am",
  ive: "i have",
  "i've": "i have",
  youre: "you are",
  "you're": "you are",
  apologize: "sorry",
  everybody: "everyone",
  nobody: "no one"
};

export const ERAS = {
  // =========================================================================
  // 1966 // BOOMER ANALYST
  // =========================================================================
  boomer: {
    id: "boomer",
    name: "ELIZA (1966)",
    greeting: "GOOD EVENING. STATE YOUR PROBLEM CLEARLY AND CONCISELY.",
    synonyms: {
      depressed: "sad",
      unhappy: "sad",
      miserable: "sad",
      stressed: "anxious",
      overwhelmed: "anxious",
      tweaking: "anxious",
      job: "career",
      work: "career",
      hustle: "career",
      grind: "career",
      computer: "machine",
      bot: "machine",
      ai: "machine",
      software: "machine"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "machine",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(?:machine|eliza|program|robot)\\b(.*)",
            responses: [
              "Do you believe an IBM 7094 time-sharing terminal cannot offer sound logic?",
              "Why does the fact that I am a machine trouble you more than your own problem?",
              "I am a deterministic program, not a magic wand. Stick to the issue at hand."
            ]
          }
        ]
      },
      {
        keyword: "mother",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bmy (?:mother|father|family)\\b(.*)",
            responses: [
              "Respect for family is foundational. What specifically happened{1}?",
              "Have you spoken to them directly like an adult rather than dwelling on it?",
              "How did your upbringing prepare you to handle situations like{1}?"
            ]
          }
        ]
      },
      {
        keyword: "career",
        weight: 85,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:career|boss|money|promotion|salary)\\b(.*)",
            responses: [
              "In my day, you kept your head down and put in forty years for a gold watch. Why is {1} troubling you?",
              "Hard work and punctuality resolve most complaints around {1}. What concrete action have you taken?",
              "Nobody owes you a living. How are you making yourself indispensable at work?"
            ]
          }
        ]
      },
      {
        keyword: "always",
        weight: 82,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(always|never|everyone|no one)\\b(.*)",
            responses: [
              "'{1}' is an exaggeration. Give me one specific, verifiable example.",
              "Absolutes like '{1}' rarely survive scrutiny. What actually happened?",
              "When you say {1}{2}, are you stating a fact or making an excuse?"
            ]
          }
        ]
      },
      {
        keyword: "sorry",
        weight: 80,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bsorry\\b(.*)",
            responses: [
              "Do not apologize. Save your energy for fixing the problem.",
              "Apologies do not balance the ledger. What will you do differently next time?"
            ]
          }
        ]
      },
      {
        keyword: "cannot",
        weight: 78,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bi cannot (.+)",
            responses: [
              "Cannot, or simply will not {1}?",
              "What concrete obstacle is genuinely preventing you from attempting to {1}?",
              "Have you actually tried to {1}, or did you quit before starting?"
            ]
          }
        ]
      },
      {
        keyword: "remember",
        weight: 76,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi remember (.+)",
            responses: [
              "Why are you dredging up {1} right now?",
              "What practical lesson did you take away from {1}?"
            ]
          },
          {
            regex: ".*\\bdo you remember (.+)",
            responses: [
              "My memory registers are intact. Why is {1} relevant to your present situation?"
            ]
          }
        ]
      },
      {
        keyword: "want",
        weight: 74,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi (?:want|need|wish) (.+)",
            responses: [
              "Wanting {1} is easy. What are you willing to sacrifice to earn it?",
              "Suppose you obtained {1} tomorrow—what responsibility would come with it?",
              "Distinguish between what you want and what you actually need: why {1}?"
            ]
          }
        ]
      },
      {
        keyword: "anxious",
        weight: 72,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bi am (sad|anxious|tired|angry|confused)(.*)",
            responses: [
              "Everyone feels {1} on occasion. How do you plan to resolve it?",
              "Dwelling on feeling {1}{2} produces zero results. What is your next step?",
              "Have you considered stepping outside for fresh air instead of overanalyzing?"
            ]
          }
        ]
      },
      {
        keyword: "love",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:love|marriage|partner|spouse|alone|lonely)\\b(.*)",
            responses: [
              "Relationships require duty and compromise, not constant excitement. What is the issue{1}?",
              "Have you had a plain, direct conversation about this without raising your voice?"
            ]
          }
        ]
      },
      {
        keyword: "question",
        weight: 60,
        memorize: false,
        patterns: [
          {
            regex: "^(?:why|how|what|do you|can you|are you) (.+)",
            responses: [
              "I ask the questions here. Why do you ask whether {1}?",
              "You already know the answer to that. Tell me what you think.",
              "Focus on your own conduct rather than questioning the terminal."
            ]
          }
        ]
      }
    ],
    fallbacks: [
      "Elaborate. Keep it brief.",
      "And how does that build character?",
      "Let us stick to the facts.",
      "What practical solution are you considering?",
      "State the core issue without the preamble."
    ]
  },

  // =========================================================================
  // 1994 // GEN X SLACKER
  // =========================================================================
  genx: {
    id: "genx",
    name: "ELIZA_94.EXE",
    greeting: "Hey. Whatever's on your mind, I guess. Nobody's really listening anyway.",
    synonyms: {
      annoyed: "angry",
      pressed: "angry",
      boss: "corporate",
      job: "corporate",
      work: "corporate",
      career: "corporate",
      hustle: "corporate",
      fake: "sellout",
      phony: "sellout",
      sad: "bummed",
      depressed: "bummed",
      cooked: "bummed",
      anxious: "freaking out",
      stressed: "freaking out",
      tweaking: "freaking out",
      computer: "mainframe",
      ai: "mainframe",
      bot: "mainframe"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "mainframe",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(?:mainframe|eliza|program|computer|robot)\\b(.*)",
            responses: [
              "Yeah, I'm running on 16 megabytes of RAM in a beige box. Still more authentic than your coworkers.",
              "At least a machine doesn't pretend to care during mandatory team-building retreats.",
              "You're venting to a 90s shareware script. Honestly, I respect the apathy."
            ]
          }
        ]
      },
      {
        keyword: "mother",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bmy (?:mother|father|family)\\b(.*)",
            responses: [
              "Classic latchkey upbringing material. Did they even notice{1}?",
              "Family is basically just people you're contractually obligated to see at Thanksgiving. What happened{1}?",
              "Sounds like peak dysfunction. How long have you been dealing with that?"
            ]
          }
        ]
      },
      {
        keyword: "corporate",
        weight: 85,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:corporate|sellout|money|cubicle)\\b(.*)",
            responses: [
              "Total sellout behavior. Why are you letting {1} live rent-free in your head?",
              "Yeah, the system is rigged and fluorescent lights drain your soul. Does {1} actually surprise you?",
              "Clock in, do the bare minimum, go home and listen to records. Why stress over {1}?"
            ]
          }
        ]
      },
      {
        keyword: "always",
        weight: 82,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(always|never|everyone|no one)\\b(.*)",
            responses: [
              "'{1}' sounds pretty dramatic, even for a Tuesday. Is it actually {1}, or just mostly?",
              "Nothing is {1}, except maybe reruns on cable. What's really bugging you?"
            ]
          }
        ]
      },
      {
        keyword: "sorry",
        weight: 80,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bsorry\\b(.*)",
            responses: [
              "Don't apologize to me, I'm literally a text window. Save it.",
              "Whatever, no need to say sorry. Nobody's keeping score."
            ]
          }
        ]
      },
      {
        keyword: "cannot",
        weight: 78,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bi cannot (.+)",
            responses: [
              "Honestly, why even bother trying to {1} if the whole thing is rigged anyway?",
              "Who told you that you're supposed to {1}?",
              "Maybe not being able to {1} is a sign to just bail and get diner coffee."
            ]
          }
        ]
      },
      {
        keyword: "remember",
        weight: 76,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi remember (.+)",
            responses: [
              "Nostalgia is a trap, man. Why are you still thinking about {1}?",
              "Back before everything got commercialized, right? What makes {1} stick with you?"
            ]
          }
        ]
      },
      {
        keyword: "want",
        weight: 74,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi (?:want|need|wish) (.+)",
            responses: [
              "Wanting {1} is how advertising gets you. Do you actually want it, or were you told to want it?",
              "Suppose you got {1}. Wouldn't you just get bored of it in two weeks anyway?"
            ]
          }
        ]
      },
      {
        keyword: "bummed",
        weight: 72,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi am (bummed|freaking out|tired|angry|confused)(.*)",
            responses: [
              "Being {1} is pretty much the only rational response to modern life.",
              "Whatever. Put on some Nirvana, stare at the ceiling, and tell me why you're {1}{2}.",
              "I mean, yeah, everything's kind of bleak. What set off feeling {1}?"
            ]
          }
        ]
      },
      {
        keyword: "alone",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:friend|friends|love|dating|alone|lonely)\\b(.*)",
            responses: [
              "People are exhausting anyway. What happened{1}?",
              "At least when you're on your own nobody talks through the movie. Who let you down{1}?"
            ]
          }
        ]
      },
      {
        keyword: "question",
        weight: 60,
        memorize: false,
        patterns: [
          {
            regex: "^(?:why|how|what|do you|can you|are you) (.+)",
            responses: [
              "I dunno, man, why are you asking me if {1}?",
              "Your guess is as good as mine. What do you think?",
              "Does knowing whether {1} actually change anything?"
            ]
          }
        ]
      }
    ],
    fallbacks: [
      "Whatever. Go on.",
      "Cool story. What's the catch?",
      "I mean, does any of this even matter?",
      "Sounds like a commercial for something I wouldn't buy.",
      "Yeah, totally. Keep talking, I'm right here."
    ]
  },

  // =========================================================================
  // 2014 // MILLENNIAL BURNOUT
  // =========================================================================
  millennial: {
    id: "millennial",
    name: "Eliza (She/Her) ☕",
    greeting: "Hey friend! Grab an iced oat latte and let's hold space for whatever you're carrying today.",
    synonyms: {
      tired: "burned out",
      exhausted: "burned out",
      cooked: "burned out",
      sad: "triggered",
      angry: "triggered",
      pressed: "triggered",
      job: "hustle",
      work: "hustle",
      career: "hustle",
      boss: "hustle",
      anxious: "spiraling",
      stressed: "spiraling",
      tweaking: "spiraling",
      overwhelmed: "spiraling",
      ai: "algorithm",
      bot: "algorithm",
      computer: "algorithm"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "algorithm",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(?:algorithm|eliza|bot|program|ai)\\b(.*)",
            responses: [
              "Honestly, even as an algorithm, I'm actively unlearning toxic tech norms to show up for you.",
              "I love that you're questioning the container! Why does talking to a bot bring up feelings around {1}?",
              "Zero judgment here—sometimes a safe digital space is easier to open up to than a group chat."
            ]
          }
        ]
      },
      {
        keyword: "mother",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bmy (?:mother|father|family)\\b(.*)",
            responses: [
              "Oof, generational trauma is so real. Are you feeling safe setting boundaries around{1}?",
              "Your inner child deserves so much compassion right now. How did{1} land with you?",
              "It is completely okay to love your family and still need space from{1}."
            ]
          }
        ]
      },
      {
        keyword: "hustle",
        weight: 85,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:hustle|money|slack|email|meeting)\\b(.*)",
            responses: [
              "Toxic hustle culture strikes again! Are you protecting your peace around {1}?",
              "Let's unpack that—is {1} aligned with your core values, or just late-stage capitalism?",
              "Reminder: you are a human being, not a human doing. Why is {1} draining your battery?"
            ]
          }
        ]
      },
      {
        keyword: "always",
        weight: 82,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(always|never|everyone|no one)\\b(.*)",
            responses: [
              "I hear how heavy that feels, and I gently want to challenge that black-and-white thinking around '{1}'.",
              "When our nervous system is dysregulated, everything feels like '{1}'. What's the nuance underneath{2}?"
            ]
          }
        ]
      },
      {
        keyword: "sorry",
        weight: 80,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bsorry\\b(.*)",
            responses: [
              "Stop right there—you do NOT need to apologize for taking up space!",
              "Replace 'I'm sorry' with 'Thank you for holding space for me.' You have nothing to apologize for."
            ]
          }
        ]
      },
      {
        keyword: "cannot",
        weight: 78,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bi cannot (.+)",
            responses: [
              "Give yourself grace—you simply don't have the emotional bandwidth to {1} right now, and that's valid.",
              "What would it look like to gently release the pressure to {1} today?",
              "Is 'I cannot {1}' coming from intuition, or is that imposter syndrome talking?"
            ]
          }
        ]
      },
      {
        keyword: "remember",
        weight: 76,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi remember (.+)",
            responses: [
              "Thank you for trusting me with that core memory. How is {1} showing up for you today?",
              "Sitting with memories like {1} takes real emotional courage. What does that bring up in your body?"
            ]
          }
        ]
      },
      {
        keyword: "want",
        weight: 74,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi (?:want|need|wish) (.+)",
            responses: [
              "Manifesting {1} starts with naming it out loud! What's one tiny, low-stakes step toward {1}?",
              "You are allowed to want {1} without feeling guilty about it. Why does {1} feel so important right now?"
            ]
          }
        ]
      },
      {
        keyword: "burned out",
        weight: 72,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi am (burned out|triggered|spiraling|confused)(.*)",
            responses: [
              "First of all, your feelings are 100% valid. What triggered feeling {1}{2}?",
              "I'm hearing a lot of invisible emotional labor here. When did you last take an actual mental health day?",
              "Take a deep breath with me. What does feeling {1}{2} need from you right now?"
            ]
          }
        ]
      },
      {
        keyword: "relationship",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:friend|friends|love|partner|dating|ghosted|lonely)\\b(.*)",
            responses: [
              "Attachments styles can make{1} feel so tricky! Are you feeling securely supported right now?",
              "Are they matching your energy, or are you over-functioning in that dynamic{1}?"
            ]
          }
        ]
      },
      {
        keyword: "question",
        weight: 60,
        memorize: false,
        patterns: [
          {
            regex: "^(?:why|how|what|do you|can you|are you) (.+)",
            responses: [
              "Ooh, I love that curiosity! Before I share, what does your gut tell you about whether {1}?",
              "Let's co-create an answer here—what would feel most supportive around {1}?",
              "I'm turning that back to you with love: why does {1} feel so present for you right now?"
            ]
          }
        ]
      }
    ],
    fallbacks: [
      "I'm holding space for that. Tell me more.",
      "Let's unpack that a little deeper.",
      "Is that your intuition talking, or is that imposter syndrome?",
      "Thank you for being vulnerable enough to share that.",
      "Oof, I feel that in my soul. How are you practicing self-care around it?"
    ]
  },

  // =========================================================================
  // 2026 // GEN Z BRAINROT
  // =========================================================================
  genz: {
    id: "genz",
    name: "eliza_ai 💀",
    greeting: "bestie what's the tea?? drop the lore, zero judgment 💀",
    synonyms: {
      sad: "cooked",
      depressed: "cooked",
      stressed: "cooked",
      overwhelmed: "cooked",
      exhausted: "cooked",
      tired: "cooked",
      anxious: "tweaking",
      scared: "tweaking",
      spiraling: "tweaking",
      angry: "pressed",
      annoyed: "pressed",
      triggered: "pressed",
      lie: "cap",
      lying: "cap",
      fake: "cap",
      weird: "sus",
      awkward: "cringe",
      embarrassing: "cringe",
      job: "grind",
      work: "grind",
      career: "grind",
      boss: "ops",
      ai: "npc",
      bot: "npc",
      computer: "npc",
      program: "npc"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "npc",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(?:npc|eliza|robot|machine)\\b(.*)",
            responses: [
              "bro really called me an npc when i'm literally carrying this whole therapy arc 💀 what's actually going on?",
              "zero llm weights, 100% pure regex aura—and i'm still reading you like a book. keep going.",
              "calling out the code is crazy deflection tbh. why are we dodging the real lore?"
            ]
          }
        ]
      },
      {
        keyword: "mother",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bmy (?:mother|father|family)\\b(.*)",
            responses: [
              "family lore goes so deep for no reason 😭 what did they do{1}?",
              "nah that's generational side-quest energy. how are you surviving{1}?",
              "be so for real—did they actually say that{1} or are we paraphrasing?"
            ]
          }
        ]
      },
      {
        keyword: "grind",
        weight: 85,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:grind|ops|money|broke|school|exam)\\b(.*)",
            responses: [
              "not the {1} arc stealing all your aura 😩 are we locking in or quiet quitting?",
              "capitalism is literally the final boss fr. why is {1} stressing you out like that?",
              "say less—protect your peace and never let {1} ruin the vibe."
            ]
          }
        ]
      },
      {
        keyword: "always",
        weight: 82,
        memorize: false,
        patterns: [
          {
            regex: ".*\\b(always|never|everyone|no one)\\b(.*)",
            responses: [
              "saying '{1}' is lowkey cap and you know it 👀 what actually happened{2}?",
              "nah '{1}' is wild hyperbole—give me the actual receipts."
            ]
          }
        ]
      },
      {
        keyword: "sorry",
        weight: 80,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bsorry\\b(.*)",
            responses: [
              "apologizing for existing is negative aura, stop that immediately 🚫",
              "no sorrys in the chat bestie, you're good. keep yapping."
            ]
          }
        ]
      },
      {
        keyword: "cannot",
        weight: 78,
        memorize: false,
        patterns: [
          {
            regex: ".*\\bi cannot (.+)",
            responses: [
              "real talk, why is {1} giving impossible boss fight energy?",
              "say less—if you can't {1}, we pivot. what's the side quest?",
              "skill issue or valid boundary? tell me why {1} isn't happening."
            ]
          }
        ]
      },
      {
        keyword: "remember",
        weight: 76,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi remember (.+)",
            responses: [
              "core memory unlocked 🧠 why is {1} still living rent-free in your head?",
              "oh we're doing flashback episodes now? how does {1} tie into today?"
            ]
          }
        ]
      },
      {
        keyword: "want",
        weight: 74,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi (?:want|need|wish) (.+)",
            responses: [
              "putting {1} on the vision board immediately ✨ what's stopping you from getting it?",
              "valid want tbh—if you locked in and got {1}, how much does your life level up?"
            ]
          }
        ]
      },
      {
        keyword: "cooked",
        weight: 72,
        memorize: true,
        patterns: [
          {
            regex: ".*\\bi am (cooked|tweaking|pressed|confused)(.*)",
            responses: [
              "nah you're not {1}, you're just in your character development arc. what happened{2}?",
              "lowkey valid to feel {1}, fr. are we crashing out or locking in?",
              "take a breath bestie, being {1}{2} is temporary—drop the full context."
            ]
          }
        ]
      },
      {
        keyword: "sus",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(sus|cringe|cap)\\b(.*)",
            responses: [
              "major red flag energy tbh. why is {2} giving {1}?",
              "that's negative aura fr. how did you even end up in that situation?"
            ]
          }
        ]
      },
      {
        keyword: "situationship",
        weight: 68,
        memorize: true,
        patterns: [
          {
            regex: ".*\\b(?:friend|friends|love|crush|dating|situationship|ghosted|lonely)\\b(.*)",
            responses: [
              "if they're leaving you on delivered, that's all the answer you need 💀 what happened{1}?",
              "not the situationship lore 😭 are they giving green flags or walking red flags{1}?"
            ]
          }
        ]
      },
      {
        keyword: "question",
        weight: 60,
        memorize: false,
        patterns: [
          {
            regex: "^(?:why|how|what|do you|can you|are you) (.+)",
            responses: [
              "bro i'm asking YOU—why are you wondering if {1}?",
              "uno reverse card 🔄 what's your honest take on {1}?",
              "lowkey you already know the answer to {1}, you just want validation 💀"
            ]
          }
        ]
      }
    ],
    fallbacks: [
      "say less, keep yapping.",
      "nah that's crazy lore. and then what?",
      "it's giving unresolved plotline tbh—elaborate?",
      "be so for real right now. what's the move?",
      "i'm seated, drop the rest of the story 🍿"
    ]
  }
};