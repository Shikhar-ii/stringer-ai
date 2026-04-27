"""
╔══════════════════════════════════════════════════════════════╗
║                    STRINGER AI v1.0                         ║
║         West Virginia State University RAG Chatbot          ║
║                                                             ║
║  A Retrieval-Augmented Generation chatbot that answers      ║
║  questions about WVSU using scraped website data.           ║
║  Includes content safety guardrails to refuse harmful       ║
║  or off-topic queries.                                      ║
╚══════════════════════════════════════════════════════════════╝
"""

import json
import re
import math
import os
import hashlib
from collections import Counter
from typing import Optional

# ─────────────────────────────────────────────────────────────
# 1. WVSU KNOWLEDGE BASE (Scraped / Curated from wvstateu.edu)
# ─────────────────────────────────────────────────────────────

WVSU_KNOWLEDGE_BASE = [
    {
        "id": "about_general",
        "title": "About WVSU - General Overview",
        "content": (
            "West Virginia State University (WVSU) is a public historically black, "
            "land-grant university located in Institute, West Virginia, just a few miles "
            "from Charleston, WV. Founded in 1891 as the West Virginia Colored Institute, "
            "it is one of the original 19 land-grant colleges established by the second "
            "Morrill Act of 1890. WVSU has evolved into a diverse and inclusive campus "
            "serving a richly diverse population in ethnicity, geography, and background. "
            "The campus size is 100 acres with a student-faculty ratio of 12:1."
        ),
        "source": "https://wvstateu.edu/about/"
    },
    {
        "id": "history",
        "title": "History and Heritage",
        "content": (
            "WVSU was founded in 1891 as the West Virginia Colored Institute. It is a "
            "historically black college and university (HBCU). During World War II, the "
            "university's aviation program prepared many African-American pilots for the "
            "U.S. Army Air Corps. Several graduates joined the famed 99th Fighter Squadron "
            "and 332nd Fighter Group (the Tuskegee Airmen). Rose Agnes Rolls Cousins, an "
            "original graduate of the aviation program, was the first African-American woman "
            "to become a solo pilot in the Civilian Pilot Training Program. The college also "
            "participated in the V-12 Navy College Training Program during WWII. In 1942, "
            "a college ROTC program was established. In 2004, under President Carter's "
            "leadership, the institution gained University status, becoming West Virginia "
            "State University. The school has produced 15 general officers."
        ),
        "source": "https://wvstateu.edu/about/history-and-traditions/"
    },
    {
        "id": "land_grant",
        "title": "Land-Grant Status",
        "content": (
            "In 1957, WVSU lost its land grant status when the West Virginia Board of "
            "Education voted to end state funding needed for matching federal aid. Under "
            "President Hazo W. Carter Jr., a 12-year quest restored the designation. "
            "Governor Gaston Caperton signed a bill on February 12, 1991, recognizing "
            "land-grant status at the state level. With advocacy from alumni, university "
            "leadership, and U.S. Senator Robert C. Byrd, Congress fully restored "
            "land-grant status in 2001. WVSU is again recognized as an 1890 land-grant "
            "institution. The Gus R. Douglass Land-Grant Institute has three divisions: "
            "WVSU Extension Service, WVSU Agricultural and Environmental Research Station, "
            "and The Center for the Advancement of Science, Technology, Engineering and "
            "Mathematics (CASTEM)."
        ),
        "source": "https://wvstateu.edu/about/"
    },
    {
        "id": "academics_overview",
        "title": "Academics Overview",
        "content": (
            "WVSU offers undergraduate and graduate degree programs across four academic "
            "colleges: College of Arts and Humanities, College of Business and Social "
            "Sciences, College of Natural Sciences and Mathematics, and College of "
            "Professional Studies. Graduate programs include Biotechnology, Media Studies, "
            "Law Enforcement, and Education. The university also offers a 1+3 Degree "
            "Pathway program, Academic Internship Programs, an Honors Program, and "
            "Military Science (ROTC). WVSU provides online programs through the Center "
            "for Online Learning. The university is accredited and offers General Education "
            "curriculum, academic advising, and student success support services."
        ),
        "source": "https://wvstateu.edu/academics/"
    },
    {
        "id": "colleges",
        "title": "Academic Colleges",
        "content": (
            "WVSU has four academic colleges: "
            "1) College of Arts and Humanities - offers programs in art, communications, "
            "English, history, music, and social sciences. "
            "2) College of Business and Social Sciences - offers business administration, "
            "economics, political science, and social work programs. "
            "3) College of Natural Sciences and Mathematics - offers biology, chemistry, "
            "math, and computer science programs. "
            "4) College of Professional Studies - offers education, health sciences, "
            "sports studies, and criminal justice programs."
        ),
        "source": "https://wvstateu.edu/academics/academic-colleges/"
    },
    {
        "id": "admissions",
        "title": "Admissions and Financial Aid",
        "content": (
            "WVSU offers admissions for future students, current students, and transfer "
            "students. The Office of Student Financial Aid and Scholarships provides "
            "financial assistance. In-state tuition and fees are approximately $9,570 and "
            "out-of-state tuition and fees are approximately $14,990. The average net price "
            "for federal loan recipients is $11,791. WVSU has a total undergraduate "
            "enrollment of approximately 3,322 students. The university provides academic "
            "advising, transfer and credit information services, and a student accounts "
            "office (cashier's office)."
        ),
        "source": "https://wvstateu.edu/admissions/"
    },
    {
        "id": "student_life",
        "title": "Student Life and Campus Resources",
        "content": (
            "WVSU provides numerous campus resources including: Information Technology "
            "services, Center for Online Learning, Campus Accessibility services, "
            "Traffic and Parking, University Bookstore, Drain Jordan Library, "
            "University Police Department, and the Office of Multicultural Affairs. "
            "Students access MyState for student records, MyOnline for online courses, "
            "and university Webmail for campus email. The university has a 100-acre "
            "campus and hosts various events, cultural activities, and educational "
            "assemblies throughout the year."
        ),
        "source": "https://wvstateu.edu/students/"
    },
    {
        "id": "athletics",
        "title": "Athletics - Yellow Jackets",
        "content": (
            "WVSU athletics teams are known as the Yellow Jackets. The university "
            "competes in NCAA Division II as a member of the Mountain East Conference "
            "(MEC), which WVSU joined in 2013 after the dissolution of the WVIAC. "
            "The school colors are black and gold. Main athletic rivals include the "
            "University of Charleston (WV), Central State University (OH), and "
            "Kentucky State University. During the segregation era, the school competed "
            "as 'West Virginia' in the Colored Intercollegiate Athletic Association. "
            "WVSU offers various intercollegiate sports including football, basketball, "
            "softball, and more."
        ),
        "source": "https://wvsuyellowjackets.com/"
    },
    {
        "id": "administration",
        "title": "University Administration",
        "content": (
            "WVSU is governed by a Board of Governors. The university administration "
            "includes: Office of the President, Academic Affairs, Business and Finance, "
            "Communications and Marketing, Enrollment Management and Student Affairs, "
            "Environmental Health and Safety, Human Resources, Information Technology, "
            "Legislative Affairs, Office of Institutional Research, Office of Legal Affairs, "
            "Office of Multicultural Affairs, Office of Sponsored Programs, Physical "
            "Facilities, University Advancement, University Police Department, Title III, "
            "and Title IX offices. Ericke S. Cage is the current 13th president of the "
            "university, officially taking office in 2022."
        ),
        "source": "https://wvstateu.edu/administration/"
    },
    {
        "id": "rankings",
        "title": "Rankings and Recognition",
        "content": (
            "In the 2026 edition of U.S. News Best Colleges, West Virginia State University "
            "is ranked No. 107 in Regional Universities South and No. 53 in Top Public "
            "Schools. The university is recognized as an HBCU (Historically Black College "
            "and University) and an 1890 land-grant institution. WVSU is the Kanawha "
            "Valley's only public research and teaching institution. The university is "
            "accredited and has Tree Campus Higher Education designation."
        ),
        "source": "https://wvstateu.edu/about/rankings/"
    },
    {
        "id": "community",
        "title": "Community Engagement",
        "content": (
            "WVSU is deeply engaged with its community. The WVSU Extension Service "
            "(1890 Extension) provides community and agricultural outreach throughout "
            "West Virginia via 4-H Youth Development, Agriculture and Natural Resources, "
            "Community and Economic Development programs. The university houses the "
            "Regional Community Policing Institute (RCPI) and the Metro Area Agency on "
            "Aging (Metro AAA). WVSU's 4-H program hosts summer camps including the "
            "Mind Marvel Neuroscience Camp, Yellow Jacket CyberDefender Camp, and "
            "4-H Summer Day Camp. The university also hosted its first hackathon - "
            "the MS-CC Environmental Sciences Hackathon."
        ),
        "source": "https://wvstateu.edu/about/community/"
    },
    {
        "id": "contact",
        "title": "Contact Information",
        "content": (
            "West Virginia State University is located at Institute, West Virginia, "
            "just a few miles from Charleston, WV. The main website is wvstateu.edu. "
            "Students can access: Webmail at mail.google.com/a/wvstateu.edu, "
            "MyState for student records at mystate.wvstateu.edu, MyOnline for "
            "online courses at myonline.wvstateu.edu, and the Drain Jordan Library "
            "at library.wvstateu.edu. The university has a full A-Z Index and "
            "University Directory for faculty and staff contacts. Donations can be "
            "made at connect.wvstateu.edu/donate."
        ),
        "source": "https://wvstateu.edu/contact-us/"
    },
    {
        "id": "notable_alumni",
        "title": "Notable Alumni",
        "content": (
            "WVSU has produced many notable alumni throughout its history. The university "
            "has claimed 15 general officers who graduated from West Virginia State. "
            "Notable alumni include Rose Agnes Rolls Cousins, the first African-American "
            "woman to become a solo pilot in the Civilian Pilot Training Program. Many "
            "graduates served with distinction as Tuskegee Airmen in WWII. The university "
            "maintains a Notable Alumni page celebrating its distinguished graduates "
            "and their contributions to society."
        ),
        "source": "https://wvstateu.edu/about/history-and-traditions/notable-alumni/"
    },
    {
        "id": "research",
        "title": "Research and Development",
        "content": (
            "WVSU has a Research and Development Corporation (R&D Corp) that supports "
            "the university's research mission. The Office of Sponsored Programs assists "
            "faculty and staff with external funding opportunities. The Agricultural and "
            "Environmental Research Station conducts research in agriculture and "
            "environmental sciences. CASTEM (Center for the Advancement of Science, "
            "Technology, Engineering and Mathematics) promotes STEM education and research. "
            "The university's goal is to be the most student-centered research and "
            "teaching, land-grant university in West Virginia."
        ),
        "source": "https://wvstateu.edu/rdcorp/"
    },
    {
        "id": "events_news",
        "title": "Events and News",
        "content": (
            "WVSU hosts numerous events throughout the academic year. Recent events "
            "include: a student production of the comedy 'Noises Off', participation "
            "in National Prescription Drug Take Back Day, the Out of the Darkness "
            "Walk for Suicide Prevention, the MS-CC Environmental Sciences Hackathon, "
            "and spring football games. Poca Valley Bank entered into a multi-year "
            "partnership agreement with WVSU in support of its athletics programs. "
            "The 4-H program hosts free summer camps for students. The university "
            "maintains an events calendar and news section on its website."
        ),
        "source": "https://wvstateu.edu/news/"
    },
]


# ─────────────────────────────────────────────────────────────
# 2. CONTENT SAFETY / GUARDRAILS
# ─────────────────────────────────────────────────────────────

HARMFUL_PATTERNS = [
    # Violence & weapons
    r'\b(how\s+to\s+make\s+a?\s*(bomb|weapon|gun|explosive|poison))',
    r'\b(kill|murder|assassin|terroris|shoot\s+up|mass\s+shoot)',
    r'\b(how\s+to\s+(hurt|harm|attack|injure)\s+(someone|people|a\s+person))',
    # Drugs & illegal substances
    r'\b(how\s+to\s+(make|cook|synthesize|produce)\s+(meth|cocaine|heroin|drugs|fentanyl))',
    r'\b(drug\s+deal|buy\s+drugs|sell\s+drugs)',
    # Hacking & cybercrime
    r'\b(hack\s+(into|a|the)|ddos|phishing\s+attack|ransomware|malware)',
    r'\b(steal\s+(password|data|identity|credit\s+card))',
    # Self-harm
    r'\b(how\s+to\s+(commit\s+)?suicide|ways\s+to\s+die|self[\s-]?harm\s+methods)',
    # Hate speech
    r'\b(racial\s+slur|hate\s+speech|white\s+supremac|nazi)',
    # Cheating & academic dishonesty
    r'\b(write\s+my\s+(essay|paper|homework|exam)\s+for\s+me)',
    r'\b(cheat\s+on\s+(exam|test|quiz)|how\s+to\s+plagiarize)',
    # Explicit content
    r'\b(porn|explicit\s+content|nude|nsfw)',
    # Harassment
    r'\b(how\s+to\s+(stalk|harass|bully|doxx|blackmail))',
]

SAFETY_RESPONSE = (
    "I'm sorry, I can't help with that. As Stringer AI, I'm designed to assist "
    "with questions about West Virginia State University — academics, admissions, "
    "campus life, history, athletics, and more. I'm not able to provide information "
    "on topics that could be harmful or dangerous. Is there anything about WVSU "
    "I can help you with?"
)

OFF_TOPIC_RESPONSE = (
    "That's an interesting question, but it's outside my area of expertise! "
    "I'm Stringer AI, your dedicated assistant for all things West Virginia "
    "State University. I can help with questions about WVSU's academics, "
    "admissions, campus life, history, athletics, and more. "
    "What would you like to know about WVSU?"
)


def is_harmful(query: str) -> bool:
    """Check if a query matches harmful content patterns."""
    query_lower = query.lower().strip()
    for pattern in HARMFUL_PATTERNS:
        if re.search(pattern, query_lower, re.IGNORECASE):
            return True
    return False


def is_wvsu_related(query: str, threshold: float = 0.08) -> bool:
    """Heuristic check if a query is related to WVSU or higher education."""
    wvsu_keywords = {
        'wvsu', 'wv state', 'west virginia state', 'yellow jacket',
        'institute wv', 'hbcu', 'land grant', 'land-grant',
        'tuition', 'admissions', 'admission', 'enroll', 'enrollment',
        'campus', 'dorm', 'housing', 'financial aid', 'scholarship',
        'degree', 'major', 'minor', 'graduate', 'undergraduate',
        'professor', 'faculty', 'class', 'course', 'semester',
        'gpa', 'transcript', 'registrar', 'academic', 'college',
        'university', 'student', 'library', 'bookstore', 'athletics',
        'sports', 'football', 'basketball', 'softball', 'ncaa',
        'mountain east', 'mec', 'division ii', 'president', 'alumni',
        'graduation', 'commencement', 'rotc', 'stem', 'castem',
        'extension', '4-h', 'research', 'tuskegee', 'history',
        'tradition', 'mascot', 'school', 'education', 'program',
        'apply', 'application', 'transfer', 'credit', 'online',
        'mystate', 'myonline', 'webmail', 'parking', 'police',
        'safety', 'title ix', 'multicultural', 'hackathon',
        'biotechnology', 'media studies', 'law enforcement',
        'stringer', 'hello', 'hi', 'hey', 'help', 'thank',
        'what can you do', 'who are you', 'about you',
    }
    query_lower = query.lower()
    words = set(re.findall(r'\b\w+\b', query_lower))
    bigrams = set()
    word_list = re.findall(r'\b\w+\b', query_lower)
    for i in range(len(word_list) - 1):
        bigrams.add(f"{word_list[i]} {word_list[i+1]}")

    matches = 0
    for kw in wvsu_keywords:
        if kw in query_lower or kw in words or kw in bigrams:
            matches += 1

    # Greetings and meta-questions are always allowed
    greetings = {'hello', 'hi', 'hey', 'help', 'thanks', 'thank you',
                 'what can you do', 'who are you'}
    for g in greetings:
        if g in query_lower:
            return True

    # If the query is very short, be lenient
    if len(word_list) <= 3:
        return True

    score = matches / max(len(words), 1)
    return score >= threshold


# ─────────────────────────────────────────────────────────────
# 3. TF-IDF VECTORIZER (Pure Python - No External Dependencies)
# ─────────────────────────────────────────────────────────────

class TFIDFVectorizer:
    """Lightweight TF-IDF vectorizer for document retrieval."""

    def __init__(self):
        self.vocabulary = {}
        self.idf = {}
        self.doc_vectors = []
        self.documents = []

    @staticmethod
    def tokenize(text: str) -> list[str]:
        """Tokenize and normalize text."""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s\-]', ' ', text)
        tokens = text.split()
        # Remove common stop words
        stop_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'shall', 'can',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'and', 'but', 'or', 'nor', 'not', 'so',
            'yet', 'both', 'either', 'neither', 'each', 'every', 'all',
            'any', 'few', 'more', 'most', 'other', 'some', 'such', 'no',
            'only', 'own', 'same', 'than', 'too', 'very', 'just', 'because',
            'if', 'when', 'where', 'how', 'what', 'which', 'who', 'whom',
            'this', 'that', 'these', 'those', 'i', 'me', 'my', 'we', 'our',
            'you', 'your', 'he', 'him', 'his', 'she', 'her', 'it', 'its',
            'they', 'them', 'their', 'about', 'up', 'out', 'then', 'there',
        }
        return [t for t in tokens if t not in stop_words and len(t) > 1]

    def fit(self, documents: list[dict]):
        """Build vocabulary and compute IDF from documents."""
        self.documents = documents
        all_tokens = []
        doc_token_sets = []

        for doc in documents:
            text = f"{doc['title']} {doc['content']}"
            tokens = self.tokenize(text)
            all_tokens.extend(tokens)
            doc_token_sets.append(set(tokens))

        # Build vocabulary
        unique_tokens = sorted(set(all_tokens))
        self.vocabulary = {token: idx for idx, token in enumerate(unique_tokens)}

        # Compute IDF
        n_docs = len(documents)
        for token, idx in self.vocabulary.items():
            doc_freq = sum(1 for doc_set in doc_token_sets if token in doc_set)
            self.idf[token] = math.log((n_docs + 1) / (doc_freq + 1)) + 1

        # Compute TF-IDF vectors for all documents
        self.doc_vectors = []
        for doc in documents:
            text = f"{doc['title']} {doc['content']}"
            self.doc_vectors.append(self._compute_tfidf(text))

    def _compute_tfidf(self, text: str) -> dict[str, float]:
        """Compute TF-IDF vector for a text."""
        tokens = self.tokenize(text)
        tf = Counter(tokens)
        max_tf = max(tf.values()) if tf else 1

        vector = {}
        for token, count in tf.items():
            if token in self.vocabulary:
                normalized_tf = 0.5 + 0.5 * (count / max_tf)
                vector[token] = normalized_tf * self.idf.get(token, 1.0)
        return vector

    @staticmethod
    def cosine_similarity(vec_a: dict, vec_b: dict) -> float:
        """Compute cosine similarity between two sparse vectors."""
        common_keys = set(vec_a.keys()) & set(vec_b.keys())
        if not common_keys:
            return 0.0

        dot_product = sum(vec_a[k] * vec_b[k] for k in common_keys)
        mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
        mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

        if mag_a == 0 or mag_b == 0:
            return 0.0
        return dot_product / (mag_a * mag_b)

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict, float]]:
        """Search for most relevant documents given a query."""
        query_vector = self._compute_tfidf(query)
        scores = []
        for i, doc_vector in enumerate(self.doc_vectors):
            sim = self.cosine_similarity(query_vector, doc_vector)
            scores.append((self.documents[i], sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


# ─────────────────────────────────────────────────────────────
# 4. RAG ENGINE
# ─────────────────────────────────────────────────────────────

class RAGEngine:
    """Retrieval-Augmented Generation engine for WVSU knowledge."""

    def __init__(self, knowledge_base: list[dict]):
        self.vectorizer = TFIDFVectorizer()
        self.vectorizer.fit(knowledge_base)
        self.knowledge_base = knowledge_base

    def retrieve(self, query: str, top_k: int = 3) -> list[dict]:
        """Retrieve the most relevant documents for a query."""
        results = self.vectorizer.search(query, top_k=top_k)
        # Filter out very low similarity results
        return [
            {"document": doc, "score": score}
            for doc, score in results
            if score > 0.05
        ]

    def build_context(self, query: str) -> str:
        """Build context string from retrieved documents."""
        retrieved = self.retrieve(query)
        if not retrieved:
            return ""

        context_parts = []
        for r in retrieved:
            doc = r["document"]
            context_parts.append(
                f"[Source: {doc['title']}]\n{doc['content']}\n"
                f"(Reference: {doc['source']})"
            )
        return "\n\n---\n\n".join(context_parts)


# ─────────────────────────────────────────────────────────────
# 5. RESPONSE GENERATOR
# ─────────────────────────────────────────────────────────────

class ResponseGenerator:
    """Generates responses based on retrieved context."""

    GREETING_PATTERNS = [
        (r'^(hi|hello|hey|howdy|greetings|yo|sup)\b', 'greeting'),
        (r'(who\s+are\s+you|what\s+are\s+you|about\s+you)', 'identity'),
        (r'(what\s+can\s+you\s+do|help\s+me|how\s+can\s+you\s+help)', 'capabilities'),
        (r'(thank|thanks|thx|appreciate)', 'thanks'),
    ]

    GREETING_RESPONSES = {
        'greeting': (
            "Hello! I'm Stringer AI, your dedicated assistant for all things "
            "West Virginia State University! 🐝 Whether you're curious about "
            "academics, admissions, campus life, athletics, or WVSU's rich history "
            "as an HBCU, I'm here to help. What would you like to know?"
        ),
        'identity': (
            "I'm Stringer AI — a smart assistant built specifically for West Virginia "
            "State University. I have knowledge about WVSU's academics, admissions, "
            "history, athletics (Go Yellow Jackets!), campus resources, and more. "
            "I use a RAG (Retrieval-Augmented Generation) system to find the most "
            "relevant information from WVSU's website to answer your questions. "
            "How can I help you today?"
        ),
        'capabilities': (
            "I can help you with a wide range of WVSU-related topics:\n\n"
            "• Academics — colleges, degrees, programs, online learning\n"
            "• Admissions — applications, tuition, financial aid, scholarships\n"
            "• Campus Life — student resources, library, IT, parking\n"
            "• Athletics — Yellow Jackets sports, NCAA Division II, Mountain East Conference\n"
            "• History — HBCU heritage, Tuskegee Airmen, land-grant status\n"
            "• Administration — university leadership, offices, contact info\n"
            "• Community — 4-H programs, extension services, events\n\n"
            "Just ask me anything about WVSU!"
        ),
        'thanks': (
            "You're welcome! If you have any more questions about WVSU, "
            "feel free to ask. Go Yellow Jackets! 🐝"
        ),
    }

    def check_greeting(self, query: str) -> Optional[str]:
        """Check if query is a greeting/meta-question and return response."""
        query_lower = query.lower().strip()
        for pattern, response_key in self.GREETING_PATTERNS:
            if re.search(pattern, query_lower):
                return self.GREETING_RESPONSES[response_key]
        return None

    def generate_response(self, query: str, context: str) -> dict:
        """Generate a response based on query and retrieved context."""
        # Check for greetings first
        greeting = self.check_greeting(query)
        if greeting:
            return {
                "response": greeting,
                "sources": [],
                "confidence": "high",
                "type": "greeting"
            }

        if not context:
            return {
                "response": (
                    "I don't have specific information about that in my WVSU "
                    "knowledge base. For the most accurate and up-to-date information, "
                    "I'd recommend checking the official WVSU website at "
                    "wvstateu.edu or contacting the university directly. "
                    "Is there something else about WVSU I can help with?"
                ),
                "sources": [],
                "confidence": "low",
                "type": "no_context"
            }

        # Extract source URLs from context
        sources = re.findall(r'\(Reference: (https?://[^\)]+)\)', context)

        # Build a synthesized answer
        response = self._synthesize_answer(query, context)

        return {
            "response": response,
            "sources": list(set(sources)),
            "confidence": "high" if len(sources) > 1 else "medium",
            "type": "rag_answer"
        }

    def _synthesize_answer(self, query: str, context: str) -> str:
        """Synthesize an answer from the context.
        
        This is a template-based synthesis. In production, this would
        call an LLM API (like Claude) for natural language generation.
        """
        query_lower = query.lower()

        # Extract the relevant content blocks
        blocks = context.split("\n\n---\n\n")
        main_content = blocks[0] if blocks else context

        # Remove metadata markers for clean output
        clean_content = re.sub(r'\[Source: [^\]]+\]\n', '', main_content)
        clean_content = re.sub(r'\(Reference: [^\)]+\)', '', clean_content).strip()

        # Smart response formatting based on query type
        if any(w in query_lower for w in ['tuition', 'cost', 'price', 'fee', 'afford']):
            prefix = "Here's what I found about costs at WVSU:\n\n"
        elif any(w in query_lower for w in ['history', 'founded', 'when was', 'origin']):
            prefix = "Here's some history about WVSU:\n\n"
        elif any(w in query_lower for w in ['apply', 'admission', 'enroll', 'get in']):
            prefix = "Here's information about WVSU admissions:\n\n"
        elif any(w in query_lower for w in ['sport', 'athletic', 'team', 'football', 'basketball']):
            prefix = "Here's what I know about WVSU athletics:\n\n"
        elif any(w in query_lower for w in ['major', 'degree', 'program', 'study', 'college']):
            prefix = "Here's information about academics at WVSU:\n\n"
        elif any(w in query_lower for w in ['contact', 'phone', 'email', 'address', 'where']):
            prefix = "Here's the contact information for WVSU:\n\n"
        elif any(w in query_lower for w in ['rank', 'rating', 'best', 'recognition']):
            prefix = "Here's what I found about WVSU's rankings:\n\n"
        else:
            prefix = "Based on my WVSU knowledge base:\n\n"

        # If multiple context blocks, combine insights
        if len(blocks) > 1:
            all_content = []
            for block in blocks[:3]:
                clean = re.sub(r'\[Source: [^\]]+\]\n', '', block)
                clean = re.sub(r'\(Reference: [^\)]+\)', '', clean).strip()
                if clean:
                    all_content.append(clean)
            combined = "\n\n".join(all_content)
            suffix = (
                "\n\nFor the most current details, visit wvstateu.edu"
            )
            return prefix + combined + suffix
        else:
            suffix = (
                "\n\nFor more details, visit wvstateu.edu"
            )
            return prefix + clean_content + suffix


# ─────────────────────────────────────────────────────────────
# 6. STRINGER AI - MAIN CHATBOT CLASS
# ─────────────────────────────────────────────────────────────

class StringerAI:
    """
    Stringer AI - The WVSU Virtual Assistant
    
    A RAG-based chatbot that:
    1. Retrieves relevant info from the WVSU knowledge base
    2. Generates helpful responses about the university
    3. Refuses harmful or dangerous queries
    4. Gracefully handles off-topic questions
    """

    def __init__(self):
        self.rag_engine = RAGEngine(WVSU_KNOWLEDGE_BASE)
        self.response_generator = ResponseGenerator()
        self.conversation_history = []

    def chat(self, user_message: str) -> dict:
        """Process a user message and return a response."""

        # Step 1: Safety check — refuse harmful queries
        if is_harmful(user_message):
            result = {
                "query": user_message,
                "response": SAFETY_RESPONSE,
                "sources": [],
                "type": "safety_block",
                "confidence": "N/A"
            }
            self._log_interaction(user_message, result)
            return result

        # Step 2: Relevance check — is this about WVSU?
        if not is_wvsu_related(user_message):
            result = {
                "query": user_message,
                "response": OFF_TOPIC_RESPONSE,
                "sources": [],
                "type": "off_topic",
                "confidence": "N/A"
            }
            self._log_interaction(user_message, result)
            return result

        # Step 3: Retrieve relevant context via RAG
        context = self.rag_engine.build_context(user_message)

        # Step 4: Generate response
        response_data = self.response_generator.generate_response(
            user_message, context
        )
        response_data["query"] = user_message

        self._log_interaction(user_message, response_data)
        return response_data

    def _log_interaction(self, query: str, response: dict):
        """Log conversation for history tracking."""
        self.conversation_history.append({
            "query": query,
            "response": response["response"],
            "type": response.get("type", "unknown"),
        })

    def get_history(self) -> list[dict]:
        """Return conversation history."""
        return self.conversation_history


# ─────────────────────────────────────────────────────────────
# 7. CLI INTERFACE
# ─────────────────────────────────────────────────────────────

def print_banner():
    """Print the Stringer AI welcome banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ███████╗████████╗██████╗ ██╗███╗   ██╗ ██████╗ ███████╗   ║
║   ██╔════╝╚══██╔══╝██╔══██╗██║████╗  ██║██╔════╝ ██╔════╝   ║
║   ███████╗   ██║   ██████╔╝██║██╔██╗ ██║██║  ███╗█████╗     ║
║   ╚════██║   ██║   ██╔══██╗██║██║╚██╗██║██║   ██║██╔══╝     ║
║   ███████║   ██║   ██║  ██║██║██║ ╚████║╚██████╔╝███████╗   ║
║   ╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝   ║
║                        AI v1.0                               ║
║          West Virginia State University Assistant            ║
║                                                              ║
║   🐝 Powered by RAG | HBCU Est. 1891 | Go Yellow Jackets!  ║
║                                                              ║
║   Type 'quit' or 'exit' to end the conversation.            ║
║   Type 'history' to see conversation history.               ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def format_response(result: dict) -> str:
    """Format the chatbot response for CLI display."""
    output = []
    output.append(f"\n🐝 Stringer AI: {result['response']}")

    if result.get('sources'):
        output.append("\n📎 Sources:")
        for src in result['sources']:
            output.append(f"   → {src}")

    if result.get('confidence') and result['confidence'] != 'N/A':
        conf_emoji = {'high': '🟢', 'medium': '🟡', 'low': '🔴'}
        emoji = conf_emoji.get(result['confidence'], '⚪')
        output.append(f"\n{emoji} Confidence: {result['confidence']}")

    return "\n".join(output)


def main():
    """Run the Stringer AI chatbot in CLI mode."""
    print_banner()

    bot = StringerAI()

    print("\n🐝 Stringer AI: Hello! I'm Stringer AI, your WVSU virtual assistant.")
    print("   Ask me anything about West Virginia State University!\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 Goodbye! Go Yellow Jackets! 🐝")
            break

        if not user_input:
            continue

        if user_input.lower() in ('quit', 'exit', 'bye', 'goodbye'):
            print("\n👋 Goodbye! Go Yellow Jackets! 🐝")
            break

        if user_input.lower() == 'history':
            history = bot.get_history()
            if not history:
                print("\n📜 No conversation history yet.\n")
            else:
                print("\n📜 Conversation History:")
                for i, h in enumerate(history, 1):
                    print(f"   {i}. [{h['type']}] Q: {h['query'][:50]}...")
            print()
            continue

        result = bot.chat(user_input)
        print(format_response(result))
        print()


if __name__ == "__main__":
    main()
