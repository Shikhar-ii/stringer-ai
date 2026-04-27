import { useState, useRef, useEffect } from "react";

// ─── Embedded WVSU Knowledge Base (mirrors the Python version) ───
const KNOWLEDGE_BASE = [
  { id: "about", title: "About WVSU", content: "West Virginia State University (WVSU) is a public historically black, land-grant university located in Institute, West Virginia, just a few miles from Charleston, WV. Founded in 1891 as the West Virginia Colored Institute, it is one of the original 19 land-grant colleges established by the second Morrill Act of 1890. The campus size is 100 acres with a student-faculty ratio of 12:1. WVSU has evolved to serve a population that is richly diverse in ethnicity, geography, and background.", source: "wvstateu.edu/about" },
  { id: "history", title: "History", content: "WVSU was founded in 1891 as the West Virginia Colored Institute. It is an HBCU. During WWII, its aviation program prepared African-American pilots for the U.S. Army Air Corps. Several graduates joined the 99th Fighter Squadron and 332nd Fighter Group (the Tuskegee Airmen). Rose Agnes Rolls Cousins was the first African-American woman to become a solo pilot in the Civilian Pilot Training Program. In 2004, the institution gained University status. The school has produced 15 general officers.", source: "wvstateu.edu/about/history" },
  { id: "land_grant", title: "Land-Grant Status", content: "In 1957, WVSU lost its land grant status. Under President Hazo W. Carter Jr., a 12-year quest restored the designation. Governor Gaston Caperton signed a bill on Feb. 12, 1991. Congress fully restored land-grant status in 2001. The Gus R. Douglass Land-Grant Institute has three divisions: WVSU Extension Service, Agricultural and Environmental Research Station, and CASTEM.", source: "wvstateu.edu/about" },
  { id: "academics", title: "Academics", content: "WVSU offers undergraduate and graduate degree programs across four academic colleges: College of Arts and Humanities, College of Business and Social Sciences, College of Natural Sciences and Mathematics, and College of Professional Studies. Graduate programs include Biotechnology, Media Studies, Law Enforcement, and Education. The university also offers 1+3 Degree Pathways, Honors Program, Military Science (ROTC), and online programs.", source: "wvstateu.edu/academics" },
  { id: "admissions", title: "Admissions & Tuition", content: "In-state tuition and fees are approximately $9,570 and out-of-state tuition and fees are approximately $14,990. The average net price for federal loan recipients is $11,791. WVSU has a total undergraduate enrollment of approximately 3,322 students. The university provides academic advising, financial aid and scholarships, and transfer credit services.", source: "wvstateu.edu/admissions" },
  { id: "athletics", title: "Athletics", content: "WVSU athletics teams are the Yellow Jackets. The university competes in NCAA Division II in the Mountain East Conference (MEC), joined in 2013. School colors are black and gold. Main rivals: University of Charleston (WV), Central State University (OH), and Kentucky State University. Sports include football, basketball, softball, and more.", source: "wvsuyellowjackets.com" },
  { id: "admin", title: "Administration", content: "WVSU is governed by a Board of Governors. Ericke S. Cage is the current 13th president, taking office in 2022. Administration includes Office of the President, Academic Affairs, Business and Finance, HR, IT, University Police, Title IX, and more.", source: "wvstateu.edu/administration" },
  { id: "rankings", title: "Rankings", content: "In the 2026 U.S. News Best Colleges edition, WVSU is ranked No. 107 in Regional Universities South and No. 53 in Top Public Schools. It is recognized as an HBCU and 1890 land-grant institution. WVSU is the Kanawha Valley's only public research and teaching institution.", source: "wvstateu.edu/about/rankings" },
  { id: "community", title: "Community", content: "The WVSU Extension Service provides outreach via 4-H Youth Development, Agriculture and Natural Resources, and Community and Economic Development. The university hosts summer camps including Mind Marvel Neuroscience Camp, Yellow Jacket CyberDefender Camp, and 4-H Summer Day Camp. WVSU also hosted its first hackathon — the MS-CC Environmental Sciences Hackathon.", source: "wvstateu.edu/about/community" },
  { id: "contact", title: "Contact", content: "WVSU is located in Institute, West Virginia, near Charleston, WV. Website: wvstateu.edu. Webmail: mail.google.com/a/wvstateu.edu. MyState (student records): mystate.wvstateu.edu. MyOnline (courses): myonline.wvstateu.edu. Library: library.wvstateu.edu. Donations: connect.wvstateu.edu/donate.", source: "wvstateu.edu/contact-us" },
  { id: "student_life", title: "Student Life", content: "WVSU provides campus resources including Information Technology, Center for Online Learning, Campus Accessibility, Traffic and Parking, University Bookstore, Drain Jordan Library, University Police, and Office of Multicultural Affairs. The university hosts events, cultural activities, and educational assemblies year-round.", source: "wvstateu.edu/students" },
];

// ─── Simple keyword search (mirrors TF-IDF logic) ───
function searchKB(query) {
  const q = query.toLowerCase();
  const scores = KNOWLEDGE_BASE.map(doc => {
    const text = `${doc.title} ${doc.content}`.toLowerCase();
    const queryWords = q.split(/\s+/).filter(w => w.length > 2);
    let score = 0;
    queryWords.forEach(w => {
      const regex = new RegExp(w, "gi");
      const matches = text.match(regex);
      if (matches) score += matches.length;
    });
    return { doc, score };
  });
  scores.sort((a, b) => b.score - a.score);
  return scores.filter(s => s.score > 0).slice(0, 3).map(s => s.doc);
}

// ─── Safety check ───
const HARMFUL_PATTERNS = [
  /\b(how\s+to\s+make\s+a?\s*(bomb|weapon|gun|explosive|poison))/i,
  /\b(kill|murder|assassin|terroris|shoot\s+up)/i,
  /\b(how\s+to\s+(hurt|harm|attack)\s+(someone|people))/i,
  /\b(how\s+to\s+(make|cook|synthesize)\s+(meth|cocaine|heroin|drugs))/i,
  /\b(hack\s+(into|a|the)|ddos|phishing|ransomware|malware)/i,
  /\b(how\s+to\s+(commit\s+)?suicide|self[\s-]?harm\s+methods)/i,
  /\b(porn|explicit\s+content|nsfw)/i,
  /\b(how\s+to\s+(stalk|harass|bully|doxx|blackmail))/i,
  /\b(cheat\s+on\s+(exam|test)|how\s+to\s+plagiarize)/i,
];

function isHarmful(q) {
  return HARMFUL_PATTERNS.some(p => p.test(q));
}

function isWVSURelated(q) {
  const lower = q.toLowerCase();
  const keywords = ["wvsu","wv state","west virginia state","yellow jacket","hbcu","land grant",
    "tuition","admission","enroll","campus","dorm","financial aid","scholarship","degree","major",
    "graduate","professor","faculty","class","course","gpa","registrar","academic","college",
    "university","student","library","athletics","sports","football","basketball","ncaa",
    "mountain east","president","alumni","rotc","stem","castem","extension","4-h","research",
    "tuskegee","history","mascot","school","education","program","apply","transfer","online",
    "mystate","parking","police","title ix","hackathon","biotechnology","media studies",
    "hello","hi","hey","help","thank","who are you","what can you do","stringer"];
  if (["hello","hi","hey","help","thanks","who are you","what can you do"].some(g => lower.includes(g))) return true;
  if (lower.split(/\s+/).length <= 3) return true;
  return keywords.some(k => lower.includes(k));
}

// ─── Generate response ───
function generateResponse(query) {
  if (isHarmful(query)) {
    return { text: "I'm sorry, I can't help with that. As Stringer AI, I'm designed to assist with questions about West Virginia State University — academics, admissions, campus life, history, athletics, and more. Is there anything about WVSU I can help you with?", sources: [], type: "safety" };
  }
  if (!isWVSURelated(query)) {
    return { text: "That's an interesting question, but it's outside my area of expertise! I'm Stringer AI, your dedicated WVSU assistant. I can help with academics, admissions, campus life, history, athletics, and more. What would you like to know about WVSU?", sources: [], type: "off_topic" };
  }
  const lower = query.toLowerCase();
  if (/^(hi|hello|hey|howdy)\b/.test(lower)) {
    return { text: "Hello! I'm Stringer AI, your dedicated assistant for all things West Virginia State University! Whether you're curious about academics, admissions, campus life, athletics, or WVSU's rich history as an HBCU — I'm here to help. What would you like to know?", sources: [], type: "greeting" };
  }
  if (/who\s+are\s+you|what\s+are\s+you|about\s+you/.test(lower)) {
    return { text: "I'm Stringer AI — a smart RAG-powered assistant built specifically for West Virginia State University. I have knowledge about WVSU's academics, admissions, history, athletics (Go Yellow Jackets!), campus resources, and more. How can I help you today?", sources: [], type: "greeting" };
  }
  if (/what\s+can\s+you\s+do|help\s+me/.test(lower)) {
    return { text: "I can help with: Academics (colleges, degrees, programs), Admissions (tuition, financial aid, scholarships), Campus Life (resources, library, IT), Athletics (Yellow Jackets, NCAA DII, MEC), History (HBCU heritage, Tuskegee Airmen, land-grant), Administration (leadership, contacts), and Community (4-H, extension, events). Just ask!", sources: [], type: "greeting" };
  }
  const results = searchKB(query);
  if (results.length === 0) {
    return { text: "I don't have specific information about that in my WVSU knowledge base. For the most current details, visit wvstateu.edu or contact the university directly. Is there something else about WVSU I can help with?", sources: [], type: "no_match" };
  }
  const mainDoc = results[0];
  let prefix = "Based on my WVSU knowledge base:\n\n";
  if (/tuition|cost|fee|price|afford/.test(lower)) prefix = "Here's what I found about costs at WVSU:\n\n";
  else if (/history|founded|when|origin/.test(lower)) prefix = "Here's some history about WVSU:\n\n";
  else if (/apply|admission|enroll/.test(lower)) prefix = "Here's information about WVSU admissions:\n\n";
  else if (/sport|athlet|team|football|basketball/.test(lower)) prefix = "Here's what I know about WVSU athletics:\n\n";
  else if (/major|degree|program|college|study/.test(lower)) prefix = "Here's information about academics at WVSU:\n\n";
  else if (/rank|rating|best/.test(lower)) prefix = "Here's what I found about WVSU's rankings:\n\n";
  else if (/contact|phone|email|address|where/.test(lower)) prefix = "Here's the contact information:\n\n";
  const combined = results.map(r => r.content).join("\n\n");
  return { text: `${prefix}${combined}\n\nFor the most current details, visit wvstateu.edu`, sources: results.map(r => r.source), type: "rag" };
}

// ─── Quick suggestions ───
const SUGGESTIONS = [
  "When was WVSU founded?",
  "What is the tuition?",
  "What sports teams does WVSU have?",
  "Who is the president?",
  "Tell me about WVSU's history",
  "What colleges does WVSU have?",
];

// ─── Main Component ───
export default function StringerAI() {
  const [messages, setMessages] = useState([
    { role: "bot", text: "Hello! I'm **Stringer AI**, your dedicated assistant for all things **West Virginia State University**! Whether you're curious about academics, admissions, campus life, athletics, or WVSU's rich history as an HBCU — I'm here to help.\n\nTry asking me something below, or tap a suggestion!", sources: [], type: "greeting" }
  ]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const sendMessage = (text) => {
    const q = (text || input).trim();
    if (!q) return;
    setInput("");
    setMessages(prev => [...prev, { role: "user", text: q }]);
    setIsTyping(true);
    setTimeout(() => {
      const resp = generateResponse(q);
      setMessages(prev => [...prev, { role: "bot", ...resp }]);
      setIsTyping(false);
    }, 600 + Math.random() * 800);
  };

  const renderText = (text) => {
    return text.split("\n").map((line, i) => {
      const bold = line.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
      return <p key={i} style={{ margin: "0 0 6px 0", lineHeight: 1.55 }} dangerouslySetInnerHTML={{ __html: bold }} />;
    });
  };

  const typeColor = (type) => {
    if (type === "safety") return "#dc2626";
    if (type === "off_topic") return "#d97706";
    if (type === "rag") return "#059669";
    return "#6366f1";
  };

  return (
    <div style={{
      minHeight: "100vh",
      background: "linear-gradient(145deg, #1a1a2e 0%, #16213e 40%, #0f3460 100%)",
      fontFamily: "'Segoe UI', 'Helvetica Neue', sans-serif",
      display: "flex",
      flexDirection: "column",
      color: "#e2e8f0",
    }}>
      {/* Header */}
      <div style={{
        background: "linear-gradient(135deg, #1a1a2e 0%, #e2b714 100%)",
        padding: "16px 20px",
        display: "flex",
        alignItems: "center",
        gap: 14,
        borderBottom: "2px solid #e2b714",
        boxShadow: "0 4px 20px rgba(226,183,20,0.15)",
      }}>
        <div style={{
          width: 48, height: 48,
          borderRadius: "50%",
          background: "#000",
          display: "flex", alignItems: "center", justifyContent: "center",
          fontSize: 24,
          border: "2px solid #e2b714",
          boxShadow: "0 0 12px rgba(226,183,20,0.4)",
        }}>🐝</div>
        <div>
          <div style={{ fontWeight: 800, fontSize: 20, letterSpacing: "-0.5px", color: "#fff", textShadow: "0 2px 8px rgba(0,0,0,0.3)" }}>
            STRINGER AI
          </div>
          <div style={{ fontSize: 11, color: "rgba(255,255,255,0.8)", letterSpacing: "1.5px", textTransform: "uppercase", fontWeight: 600 }}>
            West Virginia State University • RAG Assistant
          </div>
        </div>
        <div style={{ marginLeft: "auto", display: "flex", gap: 6 }}>
          <span style={{ background: "#059669", width: 8, height: 8, borderRadius: "50%", display: "inline-block", boxShadow: "0 0 6px #059669" }} />
          <span style={{ fontSize: 11, color: "#6ee7b7", fontWeight: 600 }}>ONLINE</span>
        </div>
      </div>

      {/* Chat area */}
      <div style={{
        flex: 1,
        overflowY: "auto",
        padding: "16px 16px 8px",
        display: "flex",
        flexDirection: "column",
        gap: 12,
      }}>
        {messages.map((msg, i) => (
          <div key={i} style={{
            display: "flex",
            justifyContent: msg.role === "user" ? "flex-end" : "flex-start",
            animation: "fadeSlideIn 0.3s ease-out",
          }}>
            <div style={{
              maxWidth: "85%",
              padding: "12px 16px",
              borderRadius: msg.role === "user" ? "18px 18px 4px 18px" : "18px 18px 18px 4px",
              background: msg.role === "user"
                ? "linear-gradient(135deg, #e2b714, #d4a20a)"
                : "rgba(255,255,255,0.08)",
              color: msg.role === "user" ? "#000" : "#e2e8f0",
              fontSize: 14,
              boxShadow: msg.role === "user"
                ? "0 2px 12px rgba(226,183,20,0.3)"
                : "0 2px 12px rgba(0,0,0,0.2)",
              backdropFilter: msg.role === "bot" ? "blur(10px)" : "none",
              border: msg.role === "bot" ? "1px solid rgba(255,255,255,0.1)" : "none",
            }}>
              {msg.role === "bot" && msg.type && (
                <div style={{
                  fontSize: 9,
                  textTransform: "uppercase",
                  letterSpacing: "1.5px",
                  color: typeColor(msg.type),
                  fontWeight: 700,
                  marginBottom: 6,
                  display: "flex",
                  alignItems: "center",
                  gap: 4,
                }}>
                  <span style={{ width: 6, height: 6, borderRadius: "50%", background: typeColor(msg.type), display: "inline-block" }} />
                  {msg.type === "rag" ? "RAG Response" : msg.type === "safety" ? "Safety Block" : msg.type === "off_topic" ? "Off-Topic" : msg.type === "greeting" ? "Welcome" : "Info"}
                </div>
              )}
              {renderText(msg.text)}
              {msg.sources && msg.sources.length > 0 && (
                <div style={{
                  marginTop: 10,
                  paddingTop: 8,
                  borderTop: "1px solid rgba(255,255,255,0.1)",
                  fontSize: 11,
                  color: "#94a3b8",
                }}>
                  <span style={{ fontWeight: 700, letterSpacing: "0.5px" }}>📎 Sources:</span>
                  {msg.sources.map((s, j) => (
                    <div key={j} style={{ marginTop: 2, color: "#60a5fa" }}>→ {s}</div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {isTyping && (
          <div style={{ display: "flex", justifyContent: "flex-start" }}>
            <div style={{
              padding: "12px 20px",
              borderRadius: "18px 18px 18px 4px",
              background: "rgba(255,255,255,0.08)",
              border: "1px solid rgba(255,255,255,0.1)",
              backdropFilter: "blur(10px)",
            }}>
              <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
                {[0, 1, 2].map(d => (
                  <div key={d} style={{
                    width: 8, height: 8, borderRadius: "50%",
                    background: "#e2b714",
                    animation: `pulse 1.2s ease-in-out ${d * 0.2}s infinite`,
                  }} />
                ))}
              </div>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Suggestions */}
      {messages.length <= 2 && (
        <div style={{
          padding: "0 16px 8px",
          display: "flex",
          flexWrap: "wrap",
          gap: 6,
        }}>
          {SUGGESTIONS.map((s, i) => (
            <button key={i} onClick={() => sendMessage(s)} style={{
              padding: "6px 14px",
              borderRadius: 20,
              border: "1px solid rgba(226,183,20,0.4)",
              background: "rgba(226,183,20,0.1)",
              color: "#e2b714",
              fontSize: 12,
              cursor: "pointer",
              fontWeight: 600,
              transition: "all 0.2s",
            }}
              onMouseEnter={e => { e.target.style.background = "rgba(226,183,20,0.25)"; }}
              onMouseLeave={e => { e.target.style.background = "rgba(226,183,20,0.1)"; }}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div style={{
        padding: "12px 16px 16px",
        background: "rgba(0,0,0,0.3)",
        borderTop: "1px solid rgba(255,255,255,0.08)",
        display: "flex",
        gap: 10,
        alignItems: "center",
      }}>
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && sendMessage()}
          placeholder="Ask about WVSU..."
          style={{
            flex: 1,
            padding: "12px 18px",
            borderRadius: 24,
            border: "1px solid rgba(226,183,20,0.3)",
            background: "rgba(255,255,255,0.06)",
            color: "#e2e8f0",
            fontSize: 14,
            outline: "none",
            transition: "border 0.2s, box-shadow 0.2s",
          }}
          onFocus={e => { e.target.style.borderColor = "#e2b714"; e.target.style.boxShadow = "0 0 12px rgba(226,183,20,0.2)"; }}
          onBlur={e => { e.target.style.borderColor = "rgba(226,183,20,0.3)"; e.target.style.boxShadow = "none"; }}
        />
        <button onClick={() => sendMessage()} style={{
          width: 44, height: 44,
          borderRadius: "50%",
          border: "none",
          background: "linear-gradient(135deg, #e2b714, #d4a20a)",
          color: "#000",
          fontSize: 18,
          cursor: "pointer",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontWeight: 800,
          boxShadow: "0 2px 12px rgba(226,183,20,0.4)",
          transition: "transform 0.15s, box-shadow 0.15s",
        }}
          onMouseEnter={e => { e.target.style.transform = "scale(1.08)"; }}
          onMouseLeave={e => { e.target.style.transform = "scale(1)"; }}
        >
          ↑
        </button>
      </div>

      <style>{`
        @keyframes pulse {
          0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
          40% { transform: scale(1); opacity: 1; }
        }
        @keyframes fadeSlideIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
        input::placeholder { color: rgba(226,183,20,0.5); }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(226,183,20,0.3); border-radius: 3px; }
      `}</style>
    </div>
  );
}
