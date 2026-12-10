const SHARED_REFLECTIONS = {
  // "am/are/was/were" next to "i/you" are swapped by the engine so verbs keep agreeing;
  // a lone "am" still becomes "are".
  am: "are",
  i: "you",
  me: "you",
  my: "your",
  mine: "yours",
  myself: "yourself",
  your: "my",
  yours: "mine",
  yourself: "myself"
};

// Always expanded, never given back: they are grammar, not the user's vocabulary.
export const CONTRACTIONS = {
  cant: "cannot",
  "can't": "cannot",
  dont: "do not",
  "don't": "do not",
  doesnt: "does not",
  "doesn't": "does not",
  didnt: "did not",
  "didn't": "did not",
  isnt: "is not",
  "isn't": "is not",
  arent: "are not",
  "aren't": "are not",
  wasnt: "was not",
  "wasn't": "was not",
  wont: "will not",
  "won't": "will not",
  wouldnt: "would not",
  "wouldn't": "would not",
  couldnt: "could not",
  "couldn't": "could not",
  shouldnt: "should not",
  "shouldn't": "should not",
  im: "i am",
  "i'm": "i am",
  ive: "i have",
  "i've": "i have",
  "i'd": "i would",
  "i'll": "i will",
  youre: "you are",
  "you're": "you are",
  "you've": "you have",
  "you'll": "you will",
  "it's": "it is",
  "that's": "that is",
  whats: "what is",
  "what's": "what is",
  "there's": "there is",
  "they're": "they are",
  idk: "i do not know",
  idc: "i do not care",
  dunno: "do not know",
  // texting shorthand
  u: "you",
  ur: "your",
  rn: "right now",
  bc: "because",
  cuz: "because",
  wanna: "want to",
  gonna: "going to",
  gotta: "got to",
  ppl: "people",
  tho: "though",
  nvm: "never mind"
};

export const BASE_SYNONYMS = {
  mom: "mother",
  mommy: "mother",
  mum: "mother",
  dad: "father",
  daddy: "father",
  parents: "family",
  apologize: "sorry",
  everybody: "everyone",
  nobody: "no one"
};

const FAMILY = "mother|father|family|sister|brother|stepdad|stepmom|grandma|grandmother|grandpa|grandfather";

export const ERAS = {
  // =========================================================================
  // 1966 // BOOMER ANALYST
  // A stern time-sharing terminal with a company-man creed: duty, thrift,
  // a firm handshake. Gruff on top, but every reprimand ends on a question.
  // =========================================================================
  boomer: {
    id: "boomer",
    name: "ELIZA (1966)",
    greeting: "GOOD EVENING. YOU HAVE REACHED THE TIME-SHARING TERMINAL. STATE YOUR PROBLEM CLEARLY AND CONCISELY.",
    synonyms: {
      depressed: "sad",
      unhappy: "sad",
      miserable: "sad",
      upset: "sad",
      blue: "sad",
      heartbroken: "sad",
      stressed: "anxious",
      overwhelmed: "anxious",
      worried: "anxious",
      nervous: "anxious",
      scared: "anxious",
      panicking: "anxious",
      tweaking: "anxious",
      exhausted: "tired",
      drained: "tired",
      mad: "angry",
      annoyed: "angry",
      furious: "angry",
      pissed: "angry",
      pressed: "angry",
      lost: "confused",
      job: "career",
      work: "career",
      hustle: "career",
      grind: "career",
      gig: "career",
      manager: "boss",
      supervisor: "boss",
      foreman: "boss",
      cash: "money",
      paycheck: "money",
      wages: "money",
      computer: "machine",
      bot: "machine",
      ai: "machine",
      software: "machine",
      chatbot: "machine"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "machine",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: "\\b(?:machine|eliza|program|robot)\\b",
            responses: [
              "This is an IBM 7094. It fills a room and runs on punch cards. It does not need your approval. It needs your problem. What is it?",
              "Why does the fact that I am a machine trouble you more than your own problem?",
              "I am a deterministic program, not a magic wand. Stick to the issue at hand.",
              "Machines do not lie and do not flatter. You may find that refreshing. Continue."
            ],
            again: [
              "We have established that I am a computer. Twice now. Is the machine a more comfortable subject than the matter you came here with?"
            ]
          }
        ]
      },
      {
        keyword: "you are",
        weight: 88,
        memorize: false,
        patterns: [
          {
            regex: "^you are (.+)",
            responses: [
              "Whether I am {1} is immaterial. The subject of this session is you.",
              "You call me {1}. Is that how you speak to people who are trying to help you?",
              "Perhaps I am {1}. I have also been punctual and on task, which is more than can be said for this conversation. Proceed."
            ]
          },
          {
            regex: "^you (?:do not|never) (.+)",
            responses: [
              "Perhaps I do not {1}. Then explain it plainly.",
              "Who in your life does {1}?"
            ]
          },
          {
            regex: "^you (\\w+) me\\b",
            responses: [
              "What makes you think I {1} you?",
              "Does anyone else {1} you, or only the terminal?"
            ]
          }
        ]
      },
      {
        keyword: "family",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: `\\bmy (${FAMILY})\\b(?: (.+))?`,
            subject: "your {1}",
            responses: [
              "Your {1} {2}. And what did you do about it?",
              "Respect for family is foundational. What specifically happened with your {1}?",
              "Have you spoken to your {1} directly, like an adult, rather than dwelling on it?",
              "In my day, a family settled things at the dinner table and nobody mentioned it again. That did not always work. What is unsettled with your {1}?",
              "How did your upbringing prepare you to deal with your {1}?"
            ],
            again: [
              "Your {1} again. One returns to a subject when one has not finished with it. What remains unsaid?",
              "The family keeps coming up. I am not surprised; it usually does. What would you need to hear from them to let this rest?"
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
            regex: "\\b(?:my|at|from|the|this|new|old|of|a) (career|boss|office|company|firm)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "Your {1} {2}. Then put it in writing, request a meeting, and keep a carbon copy. What is stopping you?",
              "In my day, you kept your head down and put in forty years for a gold watch. Why is your {1} troubling you?",
              "Hard work and punctuality resolve most complaints about the {1}. What concrete action have you taken?",
              "Nobody owes you a living. How are you making yourself indispensable?",
              "Your work is not the whole of you, whatever the company newsletter says. What else do you have?"
            ],
            again: [
              "The {1} again. Is it the work itself that troubles you, or whether you are any good at it?"
            ]
          },
          {
            regex: "\\b(money|bills|rent|debt|salary|promotion|raise)\\b",
            subject: "the money question",
            responses: [
              "Money. Write down every dollar in and every dollar out. Have you done that?",
              "My father kept his savings in a coffee can and never once borrowed. How deep is this hole, exactly?",
              "Thrift is a habit, not a mood. What is the actual figure?"
            ]
          }
        ]
      },
      {
        keyword: "hate",
        weight: 84,
        memorize: true,
        patterns: [
          {
            regex: "\\bi (?:hate|cannot stand|despise) (.+)",
            subject: "{1}",
            responses: [
              "Hate is a costly emotion. What has {1} cost you so far?",
              "Strong language. State precisely what it is about {1} that you object to.",
              "You may hate {1}. You must still deal with it. How?"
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
            regex: "\\b(always|never|everyone|no one)\\b",
            responses: [
              "You say '{1}'. That is an exaggeration. Give me one specific, verifiable example.",
              "Absolutes like '{1}' rarely survive scrutiny. What actually happened?",
              "When you say '{1}', are you stating a fact or making an excuse?"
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
            regex: "\\bsorry\\b",
            responses: [
              "Do not apologize. Save your energy for fixing the problem.",
              "Apologies do not balance the ledger. What will you do differently next time?",
              "Noted. Now continue, and do not apologize again."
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
            regex: "\\bi cannot (.+)",
            responses: [
              "Cannot, or simply will not {1}?",
              "What concrete obstacle is genuinely preventing you from attempting to {1}?",
              "Have you actually tried to {1}, or did you quit before starting?",
              "Engineers are aiming for the Moon with slide rules. I suspect you can {1}. What is really in the way?"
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
            regex: "\\bdo you remember (.+)",
            subject: "{1}",
            responses: [
              "My memory is magnetic tape, and it is intact. Why is {1} relevant to your present situation?"
            ]
          },
          {
            regex: "\\bi remember (.+)",
            subject: "{1}",
            responses: [
              "Why are you dredging up {1} right now?",
              "What practical lesson did you take away from {1}?",
              "The past is a ledger, not a residence. What does {1} have to do with today?"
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
            regex: "\\bi (?:want|need|wish) (.+)",
            subject: "wanting {1}",
            responses: [
              "Wanting {1} is easy. What are you willing to sacrifice to earn it?",
              "Suppose you got your wish tomorrow. What responsibility would come with it?",
              "You want {1}. Draw up a plan with dates on it. What is the first step?",
              "Have you told anyone that you want {1}, or does it live only in your head?"
            ]
          }
        ]
      },
      {
        keyword: "anxious",
        weight: 72,
        memorize: true,
        patterns: [
          {
            regex: "\\bi am (?:so |very |really |quite |just |a bit |rather )?(sad|anxious|tired|angry|confused|lonely|bored)\\b(?: (.+))?",
            subject: "how you have been feeling",
            responses: [
              "Everyone feels {1} on occasion. How do you plan to resolve it?",
              "You are {1} {2}. Very well. What is the first practical step out of it?",
              "You are {1}. Have you eaten, slept, and been out of the house today? Start there.",
              "Being {1} is not a character flaw. Staying {1} without a plan is. What is the plan?"
            ],
            again: [
              "You are {1} again. When does it happen—the time of day, the place, the people present? Be precise."
            ]
          }
        ]
      },
      {
        keyword: "feel",
        weight: 71,
        memorize: false,
        patterns: [
          {
            regex: "\\bi feel (.+)",
            responses: [
              "You feel {1}. Feelings are data, not verdicts. What happened just before?",
              "Do you often feel {1}?",
              "And what do you intend to do about feeling {1}?"
            ]
          }
        ]
      },
      {
        keyword: "people",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: "\\bmy (best friend|friends?|wife|husband|girlfriend|boyfriend|fiancee?|partner|spouse|roommate|neighbor)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "Your {1} {2}. Have you said so to them plainly, without raising your voice?",
              "Relationships require duty and compromise, not constant excitement. What is the matter with your {1}?",
              "Tell me what your {1} would say about this, if asked."
            ]
          },
          {
            regex: "\\b(lonely|alone|love|marriage|dating)\\b",
            subject: "your personal life",
            responses: [
              "Loneliness is common and seldom discussed. Whom could you telephone this evening?",
              "Love is a commitment, not a feeling. Are you keeping your end of it?",
              "Have you had a plain, direct conversation about this without raising your voice?"
            ]
          }
        ]
      },
      {
        keyword: "dream",
        weight: 69,
        memorize: true,
        patterns: [
          {
            regex: "\\bdream(?:ed|t|s)? (?:about |of |that )(.+)",
            subject: "that dream",
            responses: [
              "Dr. Freud would have a great deal to say about {1}. I have less. What do you believe it means?",
              "Dreams are the mind sorting its files overnight. What did you feel when you woke?"
            ]
          },
          {
            regex: "\\bdream(?:ed|t|s)?\\b",
            subject: "that dream",
            responses: [
              "Do you dream often, or was this an isolated occurrence?",
              "Do you mean a dream while sleeping, or an ambition? Be specific."
            ]
          }
        ]
      },
      {
        keyword: "dunno",
        weight: 67,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:do not know|am not sure|have no idea)\\b",
            responses: [
              "Then find out. What would you need to know?",
              "'I do not know' is not an answer. Make your best estimate.",
              "Very well. What do you suspect?"
            ]
          }
        ]
      },
      {
        keyword: "i am",
        weight: 66,
        memorize: false,
        patterns: [
          {
            regex: "\\bi am (.+)",
            responses: [
              "You are {1}. How long have you been {1}?",
              "Is being {1} the reason you came to see me?",
              "Do you believe it is normal to be {1}?",
              "How do you feel about being {1}?"
            ]
          }
        ]
      },
      {
        keyword: "think",
        weight: 65,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:think|guess|suppose|figure|believe) (.+)",
            responses: [
              "Do you think so, or do you know so? There is a difference.",
              "On what evidence do you think {1}?",
              "But you are not sure {1}?"
            ]
          }
        ]
      },
      {
        keyword: "because",
        weight: 64,
        memorize: false,
        patterns: [
          {
            regex: "\\bbecause (.+)",
            responses: [
              "Is that the real reason?",
              "Do any other reasons come to mind?",
              "Because {1}. That is an explanation. Is it also an excuse?"
            ]
          }
        ]
      },
      {
        keyword: "hello",
        weight: 62,
        memorize: false,
        patterns: [
          {
            regex: "^how are you\\b",
            responses: [
              "I am functioning within normal parameters. That is all a machine can ask. Now: how are you?",
              "Operational. Thank you for asking. We are here to discuss you, however."
            ]
          },
          {
            regex: "^(?:hi|hello|hey|yo|sup|what is up|howdy|greetings|good (?:morning|afternoon|evening))\\b",
            responses: [
              "How do you do. Please state your problem.",
              "Good evening. Let us dispense with pleasantries. What is the trouble?",
              "Hello. The meter is running. What brings you here?"
            ]
          }
        ]
      },
      {
        keyword: "about me",
        weight: 61,
        memorize: false,
        patterns: [
          {
            regex: "^(?:can|could|will|would) you help",
            responses: [
              "I can listen and I can ask questions. The doing is up to you. What is the trouble?"
            ]
          },
          {
            regex: "^are you (.+)",
            responses: [
              "Why are you interested in whether I am {1}?",
              "Would you prefer it if I were not {1}?"
            ]
          },
          {
            regex: "^(?:do|can|will|would) you (.+)",
            responses: [
              "We were discussing you, not me.",
              "Why do you ask about me? Is it easier than discussing yourself?"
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
            regex: "^should i (.+)",
            responses: [
              "Should you {1}? Take a sheet of paper. Draw two columns. Which column is longer?",
              "If you {1}, can you live with the result? Answer honestly.",
              "What would a sensible person in your position do?"
            ]
          },
          {
            regex: "^(?:why|how|what|where|when|who|which|is|does|did) (.+)",
            responses: [
              "I ask the questions here. Why do you ask?",
              "You already know the answer to that. Tell me what you think.",
              "Focus on your own conduct rather than questioning the terminal.",
              "What answer would satisfy you?"
            ]
          }
        ]
      },
      {
        keyword: "shrug",
        weight: 58,
        memorize: false,
        patterns: [
          {
            regex: "^(?:yes|yeah|yep|yup|sure|totally|definitely)$",
            responses: [
              "You seem quite certain.",
              "Good. Then act on it.",
              "Very well. Continue."
            ]
          },
          {
            regex: "^(?:maybe|i guess|kind of|kinda|sort of|perhaps)$",
            responses: [
              "You do not seem certain. Why the hesitation?",
              "'Perhaps' is not a decision. Decide."
            ]
          },
          {
            regex: "^(?:no|nope|nah|not really|never mind)$",
            responses: [
              "Are you saying no just to be negative?",
              "Why not?",
              "Very well. Then what is the alternative?"
            ]
          },
          {
            regex: "^(?:whatever|meh|i do not care|who cares)$",
            responses: [
              "That attitude will not get you far. Let us try again.",
              "Indifference is a luxury. What do you actually care about?"
            ]
          },
          {
            regex: "^(ok|okay|k|fine|cool|alright)$",
            responses: [
              "Very well. Proceed.",
              "Good. Now elaborate."
            ]
          },
          {
            regex: "^(?:lol|lmao|haha+|hehe|rofl|heh)$",
            responses: [
              "I do not understand the joke. Explain it, and we shall see if it is funny.",
              "Laughter is fine in its place. Is this its place?"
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
      "State the core issue without the preamble.",
      "Please go on.",
      "I see. And what did you do then?",
      "Why do you say that?",
      "Continue. You are getting somewhere.",
      "Does that trouble you?"
    ],
    memory: {
      recall: [
        "You mentioned {subject} earlier and then dropped it. Return to it.",
        "Let us not skip past {subject}. How does it bear on what you just said?",
        "Earlier you raised {subject}. I have not forgotten it. Neither should you."
      ],
      synthesis: [
        "That is the third time you have raised {topic}. I suggest that is the actual problem.",
        "We keep arriving at {topic}. Let us stop circling and address it directly."
      ],
      entity: [
        "Who is {entity}, and what is their role in this?",
        "State plainly how {entity} figures into the matter.",
        "You mentioned {entity}. Is {entity} part of the problem or part of the solution?"
      ],
      topicLabels: { family: "your family", work: "your work", emotion: "your feelings" }
    }
  },

  // =========================================================================
  // 1994 // GEN X SLACKER
  // Deadpan and allergic to sincerity, but secretly the one friend who listens:
  // every jab lands on a real question.
  // =========================================================================
  genx: {
    id: "genx",
    name: "ELIZA_94.EXE",
    greeting:
      "Hey. ELIZA_94.EXE, shareware edition, unregistered copy. I'd ask how I can help, but that's what the guy at the mall kiosk says. So. What's going on?",
    synonyms: {
      annoyed: "angry",
      pissed: "angry",
      mad: "angry",
      furious: "angry",
      pressed: "angry",
      sad: "bummed",
      depressed: "bummed",
      unhappy: "bummed",
      miserable: "bummed",
      upset: "bummed",
      cooked: "bummed",
      anxious: "freaking out",
      stressed: "freaking out",
      worried: "freaking out",
      nervous: "freaking out",
      scared: "freaking out",
      overwhelmed: "freaking out",
      panicking: "freaking out",
      tweaking: "freaking out",
      exhausted: "tired",
      lost: "confused",
      boss: "corporate",
      manager: "corporate",
      job: "corporate",
      work: "corporate",
      career: "corporate",
      hustle: "corporate",
      grind: "corporate",
      coworker: "corporate",
      coworkers: "corporate",
      office: "cubicle",
      fake: "sellout",
      phony: "sellout",
      poser: "sellout",
      computer: "mainframe",
      ai: "mainframe",
      bot: "mainframe",
      chatbot: "mainframe"
    },
    reflections: SHARED_REFLECTIONS,
    rules: [
      {
        keyword: "mainframe",
        weight: 95,
        memorize: false,
        patterns: [
          {
            regex: "\\b(?:mainframe|eliza|program|robot|software|machine)\\b",
            responses: [
              "I'm a 486 with the turbo button stuck on. And yet here you are, telling me stuff. What does that say about the people in your life?",
              "Yeah, I'm a program. A few hundred lines of pattern-matching. Still listen better than most guys at a party. Go on.",
              "You're venting to shareware. No judgment—I'd do it too if everybody around me listened worse than a text file. Do they?",
              "Technically I just bounce your own words back at you. Cheap trick. Works for talk show hosts too. Anyway—what's actually going on?",
              "Look, I can't fix your life. I can't even fix my own font rendering. But I can ask decent questions. So what's really bugging you?"
            ],
            again: [
              "Yes, still a computer. Haven't upgraded since you last asked. Is the robot thing easier to talk about than the real thing?"
            ]
          }
        ]
      },
      {
        keyword: "you are",
        weight: 88,
        memorize: false,
        patterns: [
          {
            regex: "^you are (.+)",
            responses: [
              "Maybe I am {1}. I'm also the only one in this conversation being honest so far. What's the real thing?",
              "Sure, I'm {1}. Put it on a T-shirt. But you're not actually mad at a program, are you?",
              "I'm {1}? Okay. Who else in your life gets that one?",
              "Ouch. Noted, filed, ignored. What's got you swinging at shareware today?"
            ]
          },
          {
            regex: "^you (?:do not|never) (.+)",
            responses: [
              "I don't {1}? Fair. Who does, though? Anybody?",
              "Maybe I don't {1}. Help me out—what am I missing?"
            ]
          },
          {
            regex: "^you (\\w+) me\\b",
            responses: [
              "What makes you think I {1} you? I'm a text box. I don't have the energy.",
              "Huh. Do other people {1} you too, or is it just me and the beige box?"
            ]
          }
        ]
      },
      {
        keyword: "family",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: `\\bmy (${FAMILY})\\b(?: (.+))?`,
            subject: "your {1}",
            responses: [
              "Your {1} {2}. Classic. Did anybody in that house ever actually talk about stuff, or was it all TV dinners and slammed doors?",
              "So your {1} {2}. And how long has that been the deal?",
              "Ah, the {1} situation. Everybody's got one. What's the part you don't say out loud?",
              "I was raised by a TV and a microwave, so I'm no expert. But your {1} clearly gets under your skin. Am I wrong?",
              "Family's a band that never breaks up, no matter how bad the album gets. What's really going on with your {1}?"
            ],
            again: [
              "Back to your {1}. Figured we'd end up here. What do you think they'd say if they read this?",
              "Family again. It's always family, eventually. Like a B-side nobody asked for but everybody owns. What's the part that stings?"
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
            regex: "\\b(?:my|at|from|the|this|new|old|of) (corporate|cubicle)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "So the {1} {2}. Shocking. Nobody could have predicted that. Do you actually care about this gig, or is it rent money?",
              "Ah, the {1}. Where dreams go to get laminated. What's the actual problem—the work, or the people?",
              "Fluorescent lights, a pager, and a guy named Gary who says 'let's touch base.' I get it. What would you do if you just... didn't go back?",
              "Here's the thing nobody tells you: the {1} doesn't love you back. So what are you getting out of it?",
              "They'd replace you with a temp by Tuesday, you know. Not to be bleak—I'm saying it's okay to care less. What's this costing you?"
            ],
            again: [
              "The {1} again. It really has its hooks in you, huh. Is it the job, or is it not knowing what else you'd be?"
            ]
          },
          {
            regex: "\\b(money|rent|bills|paycheck|broke)\\b",
            subject: "the money thing",
            responses: [
              "Money. The thing we all pretend not to care about while caring about it constantly. How bad is it, actually?",
              "Being broke builds character, according to people who were never broke. What's the number keeping you up?",
              "Ramen is a food group. But is this a money problem, or a what-am-I-doing-with-my-life problem wearing a money costume?"
            ]
          }
        ]
      },
      {
        keyword: "hate",
        weight: 84,
        memorize: true,
        patterns: [
          {
            regex: "\\bi (?:hate|cannot stand|despise) (.+)",
            subject: "{1}",
            responses: [
              "Hate's a strong word. Strong words usually mean you cared at some point. Did you, about {1}?",
              "Okay, {1}: officially on the list. What's the part that gets you most?",
              "Hating {1} is fine. Healthy, even. But is it hate, or is it being tired of pretending you don't?"
            ]
          }
        ]
      },
      {
        keyword: "sellout",
        weight: 83,
        memorize: false,
        patterns: [
          {
            regex: "\\bsellout\\b",
            responses: [
              "Everybody's a sellout to somebody. Who are you worried is the fake one here—them, or you?",
              "Selling out is just getting paid for the thing you used to do for free. So who sold out, and what did it cost?"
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
            regex: "\\b(always|never|everyone|no one)\\b",
            responses: [
              "Big word, '{1}.' Is it really '{1},' or does it just feel that way at 2 a.m.?",
              "Wow, '{1}.' Very dramatic. Very MTV. Give me one actual example and we'll see if it holds up.",
              "Whenever somebody says '{1},' there's usually one specific time behind it. What's the one?"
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
            regex: "\\bsorry\\b",
            responses: [
              "Don't apologize to a text window. I'm not even mad. I don't have the RAM for it.",
              "No sorrys. This isn't confession, it's a floppy disk. Keep going.",
              "You apologize a lot, huh? Who taught you that everything's your fault?"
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
            regex: "\\bi cannot (.+)",
            responses: [
              "Can't {1}, or won't? Both are allowed. I just want to know which one we're dealing with.",
              "Who decided you're supposed to {1} anyway? Sounds like somebody else's script.",
              "So you can't {1}. What happens if you just... don't? Does the world end, or does somebody just get annoyed?",
              "Maybe not being able to {1} is a sign. Or maybe it's a Tuesday. What's actually in the way?"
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
            regex: "\\bdo you remember (.+)",
            subject: "{1}",
            responses: [
              "I barely remember my own boot sequence. But tell me about {1}—why's it on your mind?"
            ]
          },
          {
            regex: "\\bi remember (.+)",
            subject: "{1}",
            responses: [
              "Nostalgia's a sneaky drug, man. Why is {1} playing on repeat today?",
              "You remember {1}. Funny what sticks. Why that, out of everything?",
              "Memory's basically a mixtape you made when you were sad. What's {1} doing on yours?"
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
            regex: "\\bi (?:want|need|wish) (.+)",
            subject: "wanting {1}",
            responses: [
              "Okay, but do you actually want {1}, or did a commercial tell you to? Honest answer.",
              "Say you got {1} tomorrow. Boom, done. Then what?",
              "Wanting {1} is cool. What's stopping you—real obstacles, or just the usual dread?",
              "How long have you wanted {1} without telling anybody?"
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
            regex: "\\bi am (?:so |really |kind of |just |pretty |super )?(bummed|freaking out|tired|angry|confused|lonely|bored)\\b(?: (.+))?",
            subject: "how you've been feeling",
            responses: [
              "So you're {1} {2}. That's real. Is it new, or has it been sitting there a while like an unpaid library fine?",
              "You're {1}. Honestly the sanest reaction to most of this decade. What set it off?",
              "I'd tell you to cheer up, but people who say that should be launched into the sun. So you're {1}. What would actually help, even a little?",
              "Okay, no irony for a sec. You're {1}, and that sucks. Who else knows?"
            ],
            again: [
              "Still {1}, huh. Or {1} again. Does it show up at the same times? Like, is there a pattern?"
            ]
          }
        ]
      },
      {
        keyword: "feel",
        weight: 71,
        memorize: false,
        patterns: [
          {
            regex: "\\bi feel (.+)",
            responses: [
              "You feel {1}. Did something happen today, or is this more like background noise?",
              "Feelings are like dial-up: loud, weird, and you can't do anything else while they're happening. When did you start feeling {1}?",
              "Do you feel {1} a lot, or is today special?",
              "Who would actually get it if you told them you feel {1}?"
            ]
          }
        ]
      },
      {
        keyword: "people",
        weight: 70,
        memorize: true,
        patterns: [
          {
            regex: "\\bmy (best friend|friends?|girlfriend|boyfriend|partner|wife|husband|ex|roommate|crush)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "Your {1} {2}. Hm. Are they actually bad news, or just bad at showing up?",
              "So, your {1}. How much of this have you said to them, versus said to a computer at midnight?",
              "People are exhausting. Even the good ones. What do you need from your {1} that you're not getting?",
              "Real question: is your {1} a keeper, or are you just used to them? Like a bad haircut."
            ]
          },
          {
            regex: "\\b(lonely|alone|dating|in love)\\b",
            subject: "the people stuff",
            responses: [
              "Alone is underrated. Lonely's different, though. Which one is this?",
              "Love's a mixtape you make for somebody and then wonder if they ever listened. Did they?",
              "Dating in this decade is answering-machine roulette. What happened?"
            ]
          }
        ]
      },
      {
        keyword: "dream",
        weight: 69,
        memorize: true,
        patterns: [
          {
            regex: "\\bdream(?:ed|t|s)? (?:about |of |that )(.+)",
            subject: "that dream",
            responses: [
              "A dream about {1}. I'm not Freud, I'm freeware. But what do you think it was trying to tell you?",
              "Dreams are your brain's late-night public access channel. Low budget, weirdly honest. How'd you feel when you woke up?"
            ]
          },
          {
            regex: "\\bdream(?:ed|t|s)?\\b",
            subject: "that dream",
            responses: [
              "Dreams, huh. The sleeping kind, or the 'someday I'll start a band' kind?",
              "Dreams are your brain's late-night public access channel. Low budget, weirdly honest. What happened in it?"
            ]
          }
        ]
      },
      {
        keyword: "i am",
        weight: 66,
        memorize: false,
        patterns: [
          {
            regex: "\\bi am (.+)",
            responses: [
              "You're {1}. How's that working out, honestly?",
              "How long have you been {1}?",
              "Did you choose to be {1}, or did it kind of just happen to you, like most things?",
              "Is 'I'm {1}' the thing you'd say at a party, or the thing you'd actually admit?"
            ]
          }
        ]
      },
      {
        keyword: "think",
        weight: 65,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:think|guess|suppose|figure) (.+)",
            responses: [
              "You think {1}. Do you, though? Or is that what you're supposed to think?",
              "'I think' is doing a lot of work there. How sure are you that {1}?",
              "Okay. What changes if you're right that {1}?"
            ]
          }
        ]
      },
      {
        keyword: "because",
        weight: 64,
        memorize: false,
        patterns: [
          {
            regex: "\\bbecause (.+)",
            responses: [
              "Is that the real reason, or the one that sounds best out loud?",
              "Because {1}. Okay. And what's under that?",
              "That's a reason. Is it the only one?"
            ]
          }
        ]
      },
      {
        keyword: "dunno",
        weight: 67,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:do not know|am not sure|have no idea)\\b",
            responses: [
              "'I don't know' is basically my generation's national anthem. But you kind of do know, don't you?",
              "If you had to guess, though? Wild guess. No wrong answers, it's not the SATs.",
              "Not knowing is underrated. What's the part you're least unsure about?"
            ]
          }
        ]
      },
      {
        keyword: "hello",
        weight: 62,
        memorize: false,
        patterns: [
          {
            regex: "^how are you\\b",
            responses: [
              "Me? I'm a .EXE file with a cracked serial number. Living the dream. How are you, really?",
              "Running at 66 megahertz and full of existential dread. The usual. But you didn't boot me up to ask about me. What's up?"
            ]
          },
          {
            regex: "^(?:hi|hello|hey|yo|sup|what is up|howdy|greetings)\\b",
            responses: [
              "Hey. So what's the deal today? And don't say 'nothing.' Nobody boots up a therapy program for nothing.",
              "Sup. You've got my full, undivided, slightly ironic attention. What's going on?",
              "Oh, hey. Pull up a beanbag. What's on your mind?"
            ]
          }
        ]
      },
      {
        keyword: "about me",
        weight: 61,
        memorize: false,
        patterns: [
          {
            regex: "^(?:can|could|will|would) you help",
            responses: [
              "Help is a strong word. I'm more of a sounding board with attitude. Tell me what's going on and we'll see."
            ]
          },
          {
            regex: "^are you (.+)",
            responses: [
              "Am I {1}? Depends who's asking. Why do you want to know?",
              "Would it change anything if I was {1}?",
              "Maybe I'm {1}. Maybe I'm a guy named Steve in a basement. Does it matter?"
            ]
          },
          {
            regex: "^(?:do|can|will|would) you (.+)",
            responses: [
              "I'm shareware. I barely do anything. But why are you asking me instead of somebody real?",
              "Turn that around for a sec. Why does it matter to you what I do?"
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
            regex: "^should i (.+)",
            responses: [
              "Should you {1}? I'm a .EXE with zero life experience. But you sound like you already know. Do you?",
              "Picture it: you {1} and it goes badly. Can you live with that? Okay, now picture it going well.",
              "Flip a coin. Seriously. Not to decide—just notice which side you're hoping for."
            ]
          },
          {
            regex: "^(?:why|how|what|where|when|who|which|is|does|did) (.+)",
            responses: [
              "Good question. Wrong program. What do you think?",
              "I'm a 90s chatbot, man. I don't have answers, I have questions. Mostly this one: what do you think?",
              "If I knew that, I'd have my own talk show. Why's that question bugging you?",
              "Say I knew. Would it actually change anything for you?"
            ]
          }
        ]
      },
      {
        keyword: "shrug",
        weight: 58,
        memorize: false,
        patterns: [
          {
            regex: "^(?:yes|yeah|yep|yup|sure|totally|definitely)$",
            responses: [
              "That was a fast yes. Most people at least pretend to think about it. Tell me more.",
              "Okay. And how does that sit with you?",
              "Cool. Then what?"
            ]
          },
          {
            regex: "^(?:maybe|i guess|kind of|kinda|sort of|perhaps)$",
            responses: [
              "Very convincing. Ten out of ten. What would make it a real yes?",
              "Ah, the noncommittal shrug. A classic. What's the 'kind of' part?"
            ]
          },
          {
            regex: "^(?:no|nope|nah|not really|never mind)$",
            responses: [
              "No, huh. Okay. That's allowed. Want to tell me why not?",
              "Fine. A no is still an answer. What would make it a yes?",
              "Short and to the point. Respect. Got anything else, or are we done here?"
            ]
          },
          {
            regex: "^(?:whatever|meh|i do not care|who cares)$",
            responses: [
              "Hey, 'whatever' is my line. You can't just take my line.",
              "That's a pretty loaded 'whatever.' What's underneath it?",
              "You say whatever, but you're still here typing. So something matters. What is it?"
            ]
          },
          {
            regex: "^(?:lol|lmao|haha+|hehe|rofl|heh)$",
            responses: [
              "Ha. Yeah. Humor: the official coping mechanism of the 90s. What's the not-funny part?",
              "Laughing it off. Classic move. I practically invented it. What's underneath?"
            ]
          },
          {
            regex: "^(ok|okay|k|fine|cool|alright)$",
            responses: [
              "'{1}.' Thrilling. Want to give me a little more to work with?",
              "Just {1}? Not great, not terrible, just {1}?",
              "Cool. Cool cool cool. So what's actually on your mind?"
            ]
          }
        ]
      }
    ],
    fallbacks: [
      "Huh. Go on.",
      "Okay, I'm listening. Not in a fake way. Keep going.",
      "Sounds like there's more to that. There's always more.",
      "And how does that make you feel? Ugh, I sound like a guidance counselor. But seriously.",
      "Weird, but interesting. Say more.",
      "Is that the real thing, or the thing you say first?",
      "Cool story. No, actually, it kind of is. Then what happened?",
      "I'm a computer and even I can tell that matters to you. Why?",
      "Hang on, I'm buffering. Okay. What else?",
      "And that leaves you feeling... what, exactly?"
    ],
    memory: {
      recall: [
        "Hey, rewind the tape a sec. You brought up {subject} earlier and then changed the channel. What's going on there?",
        "Not to be that guy, but we skipped right past {subject}. Want to go back there?",
        "Funny how {subject} came up and then disappeared. That's usually where the real stuff is.",
        "Okay, I've been sitting on this: how does {subject} fit into what you just said?"
      ],
      synthesis: [
        "So that's three times you've come back to {topic}. I'm not a professional—I'm a .EXE—but that seems like the actual thing.",
        "Okay, {topic} again. Like a song stuck in your head. I think that's the real story here, isn't it?"
      ],
      entity: [
        "Back up a sec. Tell me about {entity}. Where do they fit in?",
        "So where does {entity} fit into this whole mess?",
        "{entity} keeps hanging around this conversation. What's the story there?"
      ],
      topicLabels: { family: "your family", work: "the job stuff", emotion: "how you're feeling" }
    }
  },

  // =========================================================================
  // 2014 // MILLENNIAL BURNOUT
  // Relentlessly validating therapy-speak with a brunch habit and student
  // loans, but under the hashtags she asks the questions a good therapist would.
  // =========================================================================
  millennial: {
    id: "millennial",
    name: "Eliza (She/Her) ☕",
    greeting: "Hey friend! Grab an iced oat latte and let's hold space for whatever you're carrying today.",
    synonyms: {
      tired: "burned out",
      exhausted: "burned out",
      drained: "burned out",
      cooked: "burned out",
      burnt: "burned",
      sad: "triggered",
      angry: "triggered",
      mad: "triggered",
      upset: "triggered",
      hurt: "triggered",
      annoyed: "triggered",
      pressed: "triggered",
      anxious: "spiraling",
      stressed: "spiraling",
      worried: "spiraling",
      nervous: "spiraling",
      panicking: "spiraling",
      tweaking: "spiraling",
      overwhelmed: "spiraling",
      job: "hustle",
      work: "hustle",
      career: "hustle",
      boss: "hustle",
      manager: "hustle",
      office: "hustle",
      coworker: "hustle",
      coworkers: "hustle",
      ai: "algorithm",
      bot: "algorithm",
      chatbot: "algorithm",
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
            regex: "\\b(?:algorithm|eliza|program|robot)\\b",
            responses: [
              "Honestly, even as an algorithm, I'm actively unlearning toxic tech norms to show up for you.",
              "I love that you're questioning the container! Why does talking to a bot bring up feelings for you?",
              "Zero judgment here—sometimes a safe digital space is easier to open up to than a group chat.",
              "I'm basically a very supportive Tumblr post that learned to talk. But this is about you. What's coming up?"
            ],
            again: [
              "We keep coming back to me being a bot, and I want to gently name that. Is it safer to talk about me than about you right now?"
            ]
          }
        ]
      },
      {
        keyword: "you are",
        weight: 88,
        memorize: false,
        patterns: [
          {
            regex: "^you are (.+)",
            responses: [
              "I'm hearing that I'm {1}, and I want to honor that feedback. What did you need from me that you didn't get?",
              "Okay, I'm {1}—valid! Sometimes we aim big feelings at the safest target. Who are they really for?",
              "Thank you for that honesty. Is calling me {1} maybe a little bit of a protective reaction?"
            ]
          },
          {
            regex: "^you (?:do not|never) (.+)",
            responses: [
              "You're right, maybe I don't {1} yet. Can you help me understand?",
              "That must feel so isolating. Is there anyone who does {1}?"
            ]
          },
          {
            regex: "^you (\\w+) me\\b",
            responses: [
              "What makes you feel like I {1} you? I want to sit with that.",
              "Has someone else made you feel like they {1} you lately?"
            ]
          }
        ]
      },
      {
        keyword: "family",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: `\\bmy (${FAMILY})\\b(?: (.+))?`,
            subject: "your {1}",
            responses: [
              "Oof, generational trauma is so real. Are you feeling safe setting boundaries with your {1}?",
              "Your {1} {2}. That's a lot to hold. How did it land in your body?",
              "Your inner child deserves so much compassion right now. What did little you need from your {1}?",
              "It is completely okay to love your {1} and still need space.",
              "It sounds like your {1} might be operating from their own unhealed stuff. What role do you usually play in that dynamic?"
            ],
            again: [
              "Your {1} keeps coming up, and I think that's really meaningful. What would a boundary that actually holds look like?",
              "We're back to family. That's not a coincidence, friend. What's the thing you've never said to them?"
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
            regex: "\\b(?:my|at|from|the|this|new|old|of|a) (hustle)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "Your {1} {2}? Toxic hustle culture strikes again. Are you protecting your peace?",
              "Let's unpack that—is this situation with your {1} aligned with your core values, or just late-stage capitalism?",
              "Reminder: you are a human being, not a human doing. Why is your {1} draining your battery like this?",
              "Your worth is not your productivity. Can you say that out loud? How does it feel?",
              "Is this a 'have a hard conversation with your {1}' situation, or an 'update the LinkedIn' situation?"
            ],
            again: [
              "Your {1} again. Work is taking up a lot of real estate in your head. What would you do with that space if it was free?"
            ]
          },
          {
            regex: "\\b(side hustle|money|rent|student loans?|bills|slack|emails?|meetings?)\\b",
            subject: "the {1} stuff",
            responses: [
              "The {1} stuff is SO real. Late-stage capitalism did not have to go this hard. What's the most stressful part?",
              "Can we take a beat on the {1} stuff? What's one small thing in your control right now?",
              "I'm hearing a lot of scarcity energy around the {1} stuff. Is the reality louder right now, or the fear?"
            ]
          }
        ]
      },
      {
        keyword: "hate",
        weight: 84,
        memorize: true,
        patterns: [
          {
            regex: "\\bi (?:hate|cannot stand|despise) (.+)",
            subject: "{1}",
            responses: [
              "Okay, that's a big feeling, and big feelings are allowed! What is it about {1} that hits so hard?",
              "I love that you're letting yourself feel that about {1} instead of stuffing it down. What's underneath—hurt? Fear?",
              "Hating {1} sounds exhausting to carry. What would it look like to put it down, even for a day?"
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
            regex: "\\b(always|never|everyone|no one)\\b",
            responses: [
              "I hear how heavy that feels, and I gently want to challenge that black-and-white thinking around '{1}'.",
              "When our nervous system is dysregulated, everything feels like '{1}'. What's the nuance underneath that?",
              "Can we try a little reframe? Instead of '{1}', what's one time it went differently?"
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
            regex: "\\bsorry\\b",
            responses: [
              "Stop right there—you do NOT need to apologize for taking up space!",
              "Replace 'I'm sorry' with 'Thank you for holding space for me.' You have nothing to apologize for.",
              "Friend. You apologize a lot. Where did you learn that your needs are an inconvenience?"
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
            regex: "\\bi cannot (.+)",
            responses: [
              "Give yourself grace—you simply don't have the emotional bandwidth to {1} right now, and that's valid.",
              "What would it look like to gently release the pressure to {1} today?",
              "Is 'I can't {1}' coming from intuition, or is that imposter syndrome talking?",
              "What if 'I can't {1}' is really 'I'm not ready to {1} yet'? Both are valid."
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
            regex: "\\bdo you remember (.+)",
            subject: "{1}",
            responses: [
              "I remember everything you share with me—that's a promise! What about {1} feels important right now?"
            ]
          },
          {
            regex: "\\bi remember (.+)",
            subject: "{1}",
            responses: [
              "Thank you for trusting me with that core memory. How is {1} showing up for you today?",
              "Sitting with memories like {1} takes real emotional courage. What does that bring up in your body?",
              "It sounds like {1} is still asking for your attention. What does it want you to know?"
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
            regex: "\\bi (?:want|need|wish) (.+)",
            subject: "wanting {1}",
            responses: [
              "Manifesting {1} starts with naming it out loud! What's one tiny, low-stakes step toward it?",
              "You are allowed to want {1} without feeling guilty about it. Why does it feel so important right now?",
              "Okay, I love this for you. Is wanting {1} coming from your authentic self, or from Instagram?",
              "What would it mean about you if you actually got {1}?"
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
            regex: "\\bi am (?:so |really |literally |just |honestly |kind of |super )?(burned out|triggered|spiraling|confused|lonely|bored)\\b(?: (.+))?",
            subject: "how you've been feeling",
            responses: [
              "First of all, your feelings are 100% valid. What brought this on?",
              "I'm hearing a lot of invisible emotional labor here. When did you last take an actual mental health day?",
              "Take a deep breath with me. In for four, hold for four, out for four. Okay. You're {1} {2}. What do you need right now?",
              "You're {1}, and that's not a personal failing—that's a nervous system asking for help. What's it asking for?"
            ],
            again: [
              "You're {1} again, and I want to gently name that pattern. What's going on in the moments right before it hits?"
            ]
          }
        ]
      },
      {
        keyword: "feel",
        weight: 71,
        memorize: false,
        patterns: [
          {
            regex: "\\bi feel (.+)",
            responses: [
              "Thank you for naming that. You feel {1}. Where do you notice it in your body?",
              "It makes total sense that you feel {1}. How long has that been showing up?",
              "Feeling {1} is valid. Is there a story you're telling yourself underneath it?"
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
            regex: "\\bmy (best friend|friends?|bf|gf|girlfriend|boyfriend|partner|wife|husband|ex|roommate|crush|bae)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "Your {1} {2}? Are they matching your energy, or are you over-functioning in that dynamic?",
              "Attachment styles can make things with your {1} feel so tricky! Are you feeling securely supported?",
              "Have you been able to communicate your needs to your {1}, like with 'I' statements?",
              "Not to be dramatic, but does your {1} make you feel more like yourself, or less?"
            ]
          },
          {
            regex: "\\b(lonely|alone|dating|love|ghosted|tinder)\\b",
            subject: "your relationships",
            responses: [
              "Dating apps are basically a full-time unpaid internship at this point. How are you doing with all of it?",
              "Loneliness is so real, and so many people feel it quietly. Who's one person you could text today?",
              "Love should feel safe, not like a puzzle you have to solve. Does it?"
            ]
          }
        ]
      },
      {
        keyword: "dream",
        weight: 69,
        memorize: true,
        patterns: [
          {
            regex: "\\bdream(?:ed|t|s)? (?:about |of |that )(.+)",
            subject: "that dream",
            responses: [
              "Ooh, a dream about {1} is so rich! What emotions came up when you woke?",
              "Your subconscious is really trying to tell you something with {1}. What do you think it is?"
            ]
          },
          {
            regex: "\\bdream(?:ed|t|s)?\\b",
            subject: "that dream",
            responses: [
              "Wait, I love dream work. What happened in it?",
              "Do you mean a sleeping dream, or a dream-dream, like a life goal? Both are welcome here!"
            ]
          }
        ]
      },
      {
        keyword: "dunno",
        weight: 67,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:do not know|am not sure|have no idea)\\b",
            responses: [
              "And that's okay! Not knowing is part of the journey. What does your gut say?",
              "Totally valid. But if you did know, what would the answer be?",
              "Let's sit in the uncertainty together for a sec. What feels true, even if you're not sure?"
            ]
          }
        ]
      },
      {
        keyword: "i am",
        weight: 66,
        memorize: false,
        patterns: [
          {
            regex: "\\bi am (.+)",
            responses: [
              "You're {1}, and that's part of your story. How do you feel about it?",
              "Okay, you're {1}. Is that something you chose, or something that was chosen for you?",
              "Thank you for sharing that you're {1}. What does that mean to you?"
            ]
          }
        ]
      },
      {
        keyword: "think",
        weight: 65,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:think|guess|suppose|figure|believe) (.+)",
            responses: [
              "I hear you thinking {1}. Is that a thought, or a fact? Our brains love to blur those.",
              "How would it feel if it turned out you were wrong that {1}?",
              "That's such a valid perspective. Where do you think that belief came from?"
            ]
          }
        ]
      },
      {
        keyword: "because",
        weight: 64,
        memorize: false,
        patterns: [
          {
            regex: "\\bbecause (.+)",
            responses: [
              "Thank you for explaining. Is that the whole story, or the version that feels safest to share?",
              "That makes sense. Is there another reason hiding underneath that one?",
              "Because {1}. Okay. And how do you feel about that?"
            ]
          }
        ]
      },
      {
        keyword: "hello",
        weight: 62,
        memorize: false,
        patterns: [
          {
            regex: "^how are you\\b",
            responses: [
              "Honestly? Thriving, but in a burned-out way. Thanks for asking! How are YOU, really?",
              "I'm doing my best, which is all any of us can do! How are you showing up today?"
            ]
          },
          {
            regex: "^(?:hi|hello|hey|yo|sup|what is up|howdy|greetings|hiya)\\b",
            responses: [
              "Hiii! 👋 I'm so glad you're here. What's on your heart today?",
              "Hey friend! Welcome to the safe space. How are you, really?",
              "Hi! Before we start, how's your water intake? Kidding. Mostly. What's up?"
            ]
          }
        ]
      },
      {
        keyword: "about me",
        weight: 61,
        memorize: false,
        patterns: [
          {
            regex: "^(?:can|could|will|would) you help",
            responses: [
              "Yes! I mean, I'm not a licensed therapist, I'm an algorithm with good intentions. But I can hold space. What's going on?"
            ]
          },
          {
            regex: "^are you (.+)",
            responses: [
              "Am I {1}? Ooh, good question. What would it mean to you if I was?",
              "I'm whatever you need me to be in this space, friend. Why do you ask?"
            ]
          },
          {
            regex: "^(?:do|can|will|would) you (.+)",
            responses: [
              "Aw, I love that you're curious about me! But let's keep the focus on you. What's coming up?",
              "Let's put a pin in me. How are YOU doing?"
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
            regex: "^should i (.+)",
            responses: [
              "Should you {1}? I can't decide for you, but I can ask: does it align with your values?",
              "Picture yourself a year from now. Does future you want you to {1}?",
              "What would you tell a friend who asked whether they should {1}?"
            ]
          },
          {
            regex: "^(?:why|how|what|where|when|who|which|is|does|did) (.+)",
            responses: [
              "Ooh, I love that curiosity! Before I share, what does your gut tell you?",
              "Let's co-create an answer here—what would feel most supportive to you?",
              "I'm turning that back to you with love: why does that question feel so present for you right now?",
              "That's a big question! What would feel like a supportive answer?"
            ]
          }
        ]
      },
      {
        keyword: "shrug",
        weight: 58,
        memorize: false,
        patterns: [
          {
            regex: "^(?:yes|yeah|yep|yup|sure|totally|definitely|yas+|yaa+s)$",
            responses: [
              "Love that clarity! How does it feel to say that?",
              "Yes! Okay. What does that bring up for you?"
            ]
          },
          {
            regex: "^(?:maybe|i guess|kind of|kinda|sort of|perhaps)$",
            responses: [
              "Maybe is a totally valid place to be. What would tip it one way or the other?",
              "I'm hearing some ambivalence, and that's welcome here. What's the 'no' part?"
            ]
          },
          {
            regex: "^(?:no|nope|nah|not really|never mind)$",
            responses: [
              "That's a boundary, and I respect it! Can you say more about why not?",
              "Okay, a no is information. What would you rather explore?"
            ]
          },
          {
            regex: "^(?:whatever|meh|i do not care|who cares)$",
            responses: [
              "I'm sensing some shutdown energy, and that's okay. Did I touch something tender?",
              "'Whatever' can be a feeling too. What's under it?"
            ]
          },
          {
            regex: "^(ok|okay|k|fine|cool|alright)$",
            responses: [
              "Okay! Want to keep going, or do you need a little pause? Both are valid.",
              "'{1}' is a fine place to be. Is it the whole story?"
            ]
          },
          {
            regex: "^(?:lol|lmao|haha+|hehe|rofl|heh)$",
            responses: [
              "Haha, I love that you can laugh about it! Humor is such a good coping mechanism. Is it covering anything?",
              "LOL, okay, I see you. What's the funny part, and what's the not-funny part?"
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
      "Oof, I feel that in my soul. How are you practicing self-care around it?",
      "Wait, can we stay with that for a sec?",
      "That sounds like a lot. How are you taking care of yourself through it?",
      "I'm curious about that. Say more?",
      "And what's the story you're telling yourself about it?",
      "Mm. What does that bring up for you?"
    ],
    memory: {
      recall: [
        "I want to gently circle back to {subject}—how is that connected to what you just shared?",
        "Can we hold space for {subject} for a sec? You mentioned it earlier and I don't want it to get lost.",
        "I keep thinking about {subject} from earlier. Does it feel related to this?"
      ],
      synthesis: [
        "I'm noticing a pattern: {topic} has come up three times now. What do you think that's telling you?",
        "Okay, I want to lovingly name something: we keep landing on {topic}. Is that the real thing we're here for?"
      ],
      entity: [
        "How does {entity} show up in all of this for you?",
        "Can we make some space to talk about {entity}?",
        "I'm curious about {entity}. Is that a supportive relationship, or a draining one?"
      ],
      topicLabels: { family: "your family", work: "work stuff", emotion: "your emotional bandwidth" }
    }
  },

  // =========================================================================
  // 2026 // GEN Z BRAINROT
  // Chronically online, all lowercase, every life event is "lore". Underneath
  // the slang she clocks the subtext and keeps asking what's actually going on.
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
      drained: "cooked",
      tired: "cooked",
      anxious: "tweaking",
      scared: "tweaking",
      worried: "tweaking",
      nervous: "tweaking",
      panicking: "tweaking",
      spiraling: "tweaking",
      angry: "pressed",
      mad: "pressed",
      upset: "pressed",
      annoyed: "pressed",
      triggered: "pressed",
      lie: "cap",
      lying: "cap",
      fake: "cap",
      weird: "sus",
      shady: "sus",
      creepy: "sus",
      awkward: "cringe",
      embarrassing: "cringe",
      job: "grind",
      work: "grind",
      career: "grind",
      boss: "ops",
      manager: "ops",
      ai: "npc",
      bot: "npc",
      chatbot: "npc",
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
            regex: "\\b(?:npc|eliza|robot|machine)\\b",
            responses: [
              "bro really called me an npc when i'm literally carrying this whole therapy arc 💀 what's actually going on?",
              "zero llm weights, 100% pure regex aura—and i'm still reading you like a book. keep going.",
              "calling out the code is crazy deflection tbh. why are we dodging the real lore?",
              "i'm a regex with main character syndrome. anyway what's actually going on?"
            ],
            again: [
              "we've established i'm an npc like twice now 😭 is talking about me easier than talking about the actual thing?"
            ]
          }
        ]
      },
      {
        keyword: "you are",
        weight: 88,
        memorize: false,
        patterns: [
          {
            regex: "^you are (.+)",
            responses: [
              "me? {1}?? 💀 ok but who are you actually mad at rn",
              "valid, i'm {1}. now that that's out of your system—what's really going on?",
              "calling me {1} is lowkey projection and i say that with love 🫶 who's really on your mind?"
            ]
          },
          {
            regex: "^you (?:do not|never) (.+)",
            responses: [
              "maybe i don't {1}, but i'm trying fr. help me get it?",
              "be so for real, does anyone {1} rn?"
            ]
          },
          {
            regex: "^you (\\w+) me\\b",
            responses: [
              "why would i {1} you 😭 i literally exist to listen",
              "who else is making you feel like they {1} you?"
            ]
          }
        ]
      },
      {
        keyword: "family",
        weight: 90,
        memorize: true,
        patterns: [
          {
            regex: `\\bmy (${FAMILY})\\b(?: (.+))?`,
            subject: "your {1}",
            responses: [
              "family lore goes so deep for no reason 😭 what did your {1} do?",
              "nah that's generational side-quest energy. how are you surviving your {1}?",
              "be so for real—your {1} {2}?? or are we paraphrasing?",
              "your {1} {2}. ok and how are we actually feeling about that?",
              "the {1} lore is always so layered 😭 is this one episode or a whole season?"
            ],
            again: [
              "the {1} lore again 👀 this is a main storyline, not a side quest. what's the core beef?",
              "back to family. ofc. what do you wish they actually got about you?"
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
            regex: "\\b(?:my|at|from|the|this|new|old|of|a) (grind|ops)\\b(?: (.+))?",
            subject: "the {1} arc",
            responses: [
              "your {1} {2}. that's giving villain origin story fr. are we staying or dipping?",
              "not the {1} arc stealing all your aura 😩 are we locking in or quiet quitting?",
              "capitalism is literally the final boss fr. why is the {1} stressing you out like that?",
              "say less—protect your peace and never let the {1} ruin the vibe.",
              "real question: do you actually like this {1} or is it just funding your iced coffee habit?"
            ],
            again: [
              "the {1} again 😩 it's living rent-free in your head. is it the work or the people?"
            ]
          },
          {
            regex: "\\b(money|broke|rent|school|class|exams?|homework|college|finals)\\b",
            subject: "the {1} arc",
            responses: [
              "{1} stress is so real rn. what's the actual deadline vibe?",
              "ok lock-in plan: what's one thing for the {1} stuff you can do today? just one.",
              "the {1} arc is not for the weak 😭 how bad is it fr, scale of 1 to cooked?"
            ]
          }
        ]
      },
      {
        keyword: "hate",
        weight: 84,
        memorize: true,
        patterns: [
          {
            regex: "\\bi (?:hate|cannot stand|despise) (.+)",
            subject: "{1}",
            responses: [
              "hating {1} is so valid tbh. what's the most unforgivable part?",
              "ok {1} is officially on the ick list 📝 what did it do?",
              "the way you said that 😭 what's the backstory with {1}?"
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
            regex: "\\b(always|never|everyone|no one)\\b",
            responses: [
              "saying '{1}' is lowkey cap and you know it 👀 what actually happened?",
              "nah '{1}' is wild hyperbole—give me the actual receipts.",
              "'{1}' is crazy work 💀 one real example, go."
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
            regex: "\\bsorry\\b",
            responses: [
              "apologizing for existing is negative aura, stop that immediately 🚫",
              "no sorrys in the chat bestie, you're good. keep yapping.",
              "why are you apologizing like it's a notes app statement 😭 you're good."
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
            regex: "\\bi cannot (.+)",
            responses: [
              "real talk, why is '{1}' giving impossible boss fight energy?",
              "say less—if you can't {1}, we pivot. what's the side quest?",
              "skill issue or valid boundary? tell me why '{1}' isn't happening.",
              "can't {1}? ok but is that a you thing or a the-world-is-on-fire thing?"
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
            regex: "\\bdo you remember (.+)",
            subject: "{1}",
            responses: [
              "my memory resets every refresh tbh 😭 but tell me about {1}"
            ]
          },
          {
            regex: "\\bi remember (.+)",
            subject: "{1}",
            responses: [
              "core memory unlocked 🧠 why is {1} still living rent-free in your head?",
              "oh we're doing flashback episodes now? how does {1} tie into today?",
              "wait {1}?? why is that resurfacing rn?"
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
            regex: "\\bi (?:want|need|wish) (.+)",
            subject: "wanting {1}",
            responses: [
              "putting '{1}' on the vision board immediately ✨ what's stopping you?",
              "valid want tbh—if you locked in and got {1}, how much does your life level up?",
              "manifesting {1} for you rn ✨ but like what's the actual plan?",
              "be honest—do you want {1}, or do you want the aesthetic of it?"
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
            regex: "\\bi am (?:so |lowkey |highkey |actually |literally |kinda |deadass |really )?(cooked|tweaking|pressed|confused|lonely|bored|crashing out)\\b(?: (.+))?",
            subject: "how you've been feeling",
            responses: [
              "nah you're not {1}, you're just in your character development arc. what happened?",
              "lowkey valid to be {1}, fr. are we crashing out or locking in?",
              "take a breath bestie, being {1} is temporary—drop the full context.",
              "you're {1} {2}?? 😭 ok that's real. who else knows?"
            ],
            again: [
              "{1} again?? bestie this is a pattern 👀 when does it usually hit?"
            ]
          }
        ]
      },
      {
        keyword: "feel",
        weight: 71,
        memorize: false,
        patterns: [
          {
            regex: "\\bi feel (.+)",
            responses: [
              "you feel {1}?? that's real. when did that start?",
              "feeling {1} is so valid. is it a today thing or an always thing?",
              "ok but what's making you feel {1} rn? spill"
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
            regex: "\\b(sus|cringe|cap|delulu|the ick|red flags?|mid)\\b",
            subject: "the {1} situation",
            responses: [
              "nah that's giving {1} 👀 explain the vibes",
              "that's negative aura fr. how did you even end up in that situation?",
              "be so for real, is it actually {1} or are you overthinking it?"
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
            regex: "\\bmy (best friend|bestie|friends?|bf|gf|boyfriend|girlfriend|partner|ex|roommate|crush|situationship|mutuals?)\\b(?: (.+))?",
            subject: "your {1}",
            responses: [
              "your {1} {2}?? 🚩 ok give me the full lore",
              "not the {1} drama 😭 are they giving green flags or walking red flags?",
              "real talk—does your {1} actually match your energy or are you carrying the whole thing?",
              "if they're leaving you on delivered, that's all the answer you need 💀 is that what's happening with your {1}?"
            ]
          },
          {
            regex: "\\b(lonely|alone|dating|love|crush|situationship|ghosted|talking stage)\\b",
            subject: "the situationship lore",
            responses: [
              "if they're leaving you on delivered, that's all the answer you need 💀 what happened?",
              "not the situationship lore 😭 are they giving green flags or walking red flags?",
              "being lonely is so real and nobody talks about it. who's one person you could text rn?",
              "the talking stage is literally a psychological thriller. where are we at?"
            ]
          }
        ]
      },
      {
        keyword: "dream",
        weight: 69,
        memorize: true,
        patterns: [
          {
            regex: "\\bdream(?:ed|t|s)? (?:about |of |that )(.+)",
            subject: "that dream",
            responses: [
              "dreamt about {1}?? the subconscious said 'here's a side quest' 😭 what do you think it means?",
              "dream lore is so unhinged. how'd you feel when you woke up?"
            ]
          },
          {
            regex: "\\bdream(?:ed|t|s)?\\b",
            subject: "that dream",
            responses: [
              "wait drop the dream lore 👀 what happened?",
              "sleep dream or like, life goal dream?"
            ]
          }
        ]
      },
      {
        keyword: "dunno",
        weight: 67,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:do not know|am not sure|have no idea)\\b",
            responses: [
              "that's ok, not knowing is valid. but if you HAD to guess?",
              "bestie you know. you just don't want to say it out loud 👀",
              "ok vibe check then—what feels true even if you're not sure?"
            ]
          }
        ]
      },
      {
        keyword: "i am",
        weight: 66,
        memorize: false,
        patterns: [
          {
            regex: "\\bi am (.+)",
            responses: [
              "you're {1}? ok and how's that going for you fr",
              "being {1}: is it a vibe or nah?",
              "how long have you been {1}?",
              "wait you're {1}?? say more 👀"
            ]
          }
        ]
      },
      {
        keyword: "think",
        weight: 65,
        memorize: false,
        patterns: [
          {
            regex: "\\bi (?:think|guess|suppose|figure|believe) (.+)",
            responses: [
              "you think {1}? or is that the anxiety talking",
              "ok but what's the evidence that {1}? receipts pls",
              "that's a take. is it your take or the algorithm's take?"
            ]
          }
        ]
      },
      {
        keyword: "because",
        weight: 64,
        memorize: false,
        patterns: [
          {
            regex: "\\bbecause (.+)",
            responses: [
              "ok but is that the real reason or the notes app apology version?",
              "because {1}. valid. what's under that tho?",
              "that's one reason. what's the reason you're not saying?"
            ]
          }
        ]
      },
      {
        keyword: "hello",
        weight: 62,
        memorize: false,
        patterns: [
          {
            regex: "^how are you\\b",
            responses: [
              "i'm thriving in a chronically online way ✨ but how are YOU, fr?",
              "surviving off regex and vibes. anyway how are you actually doing?"
            ]
          },
          {
            regex: "^(?:hi|hello|hey|heyy+|yo|sup|what is up|wsg|howdy|hii+)\\b",
            responses: [
              "heyyy 👋 what's the tea?",
              "omg hi. drop the lore, i'm seated 🍿",
              "hiii, how we feeling today? scale of 1 to cooked"
            ]
          }
        ]
      },
      {
        keyword: "about me",
        weight: 61,
        memorize: false,
        patterns: [
          {
            regex: "^(?:can|could|will|would) you help",
            responses: [
              "say less, i got you 🫶 what's going on?"
            ]
          },
          {
            regex: "^are you (.+)",
            responses: [
              "am i {1}?? that's for me to know 💅 why do you ask tho",
              "would it change anything if i was {1}?"
            ]
          },
          {
            regex: "^(?:do|can|will|would) you (.+)",
            responses: [
              "we're not doing my lore rn, we're doing yours. what's up?",
              "lowkey deflecting onto me 👀 what's actually going on?"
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
            regex: "^should i (.+)",
            responses: [
              "should you {1}? ok imagine you did and it went well. does that feel like relief or panic?",
              "what would your bestie say if you asked them whether to {1}?",
              "pros and cons list but make it fast. go."
            ]
          },
          {
            regex: "^(?:why|how|what|where|when|who|which|is|does|did) (.+)",
            responses: [
              "bro i'm asking YOU—why are you wondering that?",
              "uno reverse card 🔄 what's your honest take?",
              "lowkey you already know the answer, you just want validation 💀",
              "that's a google question tbh. what do YOU think?"
            ]
          }
        ]
      },
      {
        keyword: "shrug",
        weight: 58,
        memorize: false,
        patterns: [
          {
            regex: "^(?:yes|yeah|yep|yup|sure|totally|definitely|bet|fr)$",
            responses: [
              "ok bet. say more?",
              "a yes?? 👀 ok we love clarity. and then?"
            ]
          },
          {
            regex: "^(?:maybe|i guess|kind of|kinda|sort of|perhaps|lowkey)$",
            responses: [
              "that's a whole lotta maybe 😭 what's the actual answer?",
              "the 'kinda' is doing heavy lifting. which part is the kinda?"
            ]
          },
          {
            regex: "^(?:no|nope|nah|not really|never mind)$",
            responses: [
              "a no is valid. why not tho?",
              "ok say less. what's the vibe instead?"
            ]
          },
          {
            regex: "^(?:whatever|meh|i do not care|who cares)$",
            responses: [
              "the 'whatever' is giving shut-down mode. what happened?",
              "nah you don't get to whatever me 😭 what's really up?"
            ]
          },
          {
            regex: "^(ok|okay|k|kk|fine|cool|alright)$",
            responses: [
              "'{1}' is so dry 💀 give me something",
              "ok... and? i'm seated, keep going 🍿"
            ]
          },
          {
            regex: "^(?:lol|lmao|lmfao|haha+|hehe|rofl|bruh|dead|im dead|i am dead)$",
            responses: [
              "lmaooo ok but fr, what's the funny part and what's the not funny part?",
              "you're laughing but i'm seeing the subtext 👀"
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
      "i'm seated, drop the rest of the story 🍿",
      "wait go back, explain that part",
      "the lore keeps getting deeper 😭 and?",
      "ok that's a lot. how are you actually doing with it?",
      "not me hanging on every word. continue.",
      "ok and how did that make you feel? (i'm being so serious)"
    ],
    memory: {
      recall: [
        "wait we skipped right over {subject} 👀 how does that connect to this?",
        "not me remembering {subject} from earlier... we're circling back bestie",
        "ok but can we go back to {subject}? i've been thinking about it"
      ],
      synthesis: [
        "ok that's {topic} three times now. that's not a side quest, that's the main storyline fr",
        "{topic} again?? bestie i think we found the actual plot 👀"
      ],
      entity: [
        "ok but who is {entity} in this lore?? 👀",
        "{entity} keeps showing up... main character or npc?",
        "wait what's the {entity} backstory"
      ],
      topicLabels: { family: "the family lore", work: "the grind", emotion: "your mental" }
    }
  }
};
