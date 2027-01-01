"""Interview selection; the original localized question bank is extended here."""
from .questions import QUESTIONS, q, LEVELS

TRACKS = {"hr":"HR", "technical":"Technical", "coding":"Coding", "mixed":"Mixed"}
PROGRAMMING = {k:k for k in ("Python","Java","C","C++","JavaScript","SQL")}
COUNTS = (5,10)

# English prompt, Telugu prompt, Hindi prompt, and three concept groups.
HR_EXTRA = {
"beginner":[
("Availability","How do you manage your time while learning?","నేర్చుకునేటప్పుడు సమయాన్ని ఎలా నిర్వహిస్తారు?","सीखते समय अपना समय कैसे संभालते हैं?","schedule|plan|priority","practice|routine|time","result|progress|review"),
("Collaboration","What makes someone a good teammate?","మంచి teammate కి ఉండాల్సిన లక్షణాలు ఏమిటి?","अच्छे teammate के क्या गुण हैं?","listen|respect|communicat*","help|support|collaborat*","responsibility|reliable|accountab*"),
("Project","Explain a project you are proud of.","మీకు గర్వంగా ఉన్న project గురించి చెప్పండి.","अपने किसी पसंदीदा project के बारे में बताएं।","project|problem|goal","built|develop*|implemented","result|outcome|learn*"),
("Motivation","What motivates you to learn something difficult?","కష్టమైన విషయాన్ని నేర్చుకోవడానికి మీ ప్రేరణ ఏమిటి?","कठिन विषय सीखने के लिए आपको क्या प्रेरित करता है?","goal|interest|motivat*","practice|effort|plan","progress|learn*|result"),
("Communication","How would you explain a difficult idea to a beginner?","కష్టమైన విషయాన్ని beginner కి ఎలా వివరిస్తారు?","कठिन विचार को beginner को कैसे समझाएंगे?","simple|clear|plain","example|analogy|demonstrat*","understand|feedback|question")],
"intermediate":[
("Conflict","Tell me about a time you supported a struggling teammate.","కష్టపడుతున్న teammate కి సహాయం చేసిన సందర్భం చెప్పండి.","संघर्ष कर रहे teammate की मदद का अनुभव बताएं।","challenge|problem|struggle","help|listen|guide","result|improv*|learn*"),
("Initiative","Describe a problem you noticed and addressed without being asked.","ఎవరూ చెప్పకుండానే మీరు గుర్తించి పరిష్కరించిన సమస్య చెప్పండి.","बिना कहे आपने कौन-सी समस्या पहचानी और हल की?","noticed|problem|issue","initiative|action|built|proposed","result|impact|improv*"),
("Reliability","What would you do if you could not finish an assigned task?","ఇచ్చిన పని పూర్తి చేయలేకపోతే ఏం చేస్తారు?","दिया गया काम पूरा न हो सके तो क्या करेंगे?","communicat*|inform|notify","plan|help|priorit*","deadline|alternative|follow up"),
("Adaptability","Give an example of learning an unfamiliar tool quickly.","కొత్త tool ని త్వరగా నేర్చుకున్న ఉదాహరణ ఇవ్వండి.","अनजान tool जल्दी सीखने का उदाहरण दें।","tool|technology|skill","documentation|practice|research","applied|result|project"),
("Communication","How did you present your work to someone unfamiliar with it?","మీ పని గురించి తెలియని వ్యక్తికి ఎలా వివరించారు?","अपने काम को उससे अनजान व्यक्ति को कैसे समझाया?","audience|context|goal","example|visual|simple","feedback|understand|result")],
"advanced":[
("Mentorship","How would you give difficult but constructive feedback?","కష్టమైన feedback ని ఉపయోగకరంగా ఎలా ఇస్తారు?","कठिन लेकिन उपयोगी feedback कैसे देंगे?","specific|evidence|example","respect|listen|empat*","action|improv*|follow up"),
("Planning","How would you resolve incompatible stakeholder priorities?","stakeholders ప్రాధాన్యతలు విభేదిస్తే ఎలా పరిష్కరిస్తారు?","stakeholders की अलग प्राथमिकताएं कैसे सुलझाएंगे?","stakeholder|listen|clarify","priority|criteria|trade-off","agree|decision|communicat*"),
("Accountability","How would you respond to a major project failure?","పెద్ద project విఫలమైతే ఎలా స్పందిస్తారు?","बड़ी project विफलता पर कैसे प्रतिक्रिया देंगे?","responsibility|ownership|acknowledge","cause|analysis|review","prevent|action|learn*"),
("Delegation","How would you delegate work across a team with unequal experience?","వివిధ అనుభవం ఉన్న team లో పని ఎలా పంచుతారు?","अलग अनुभव वाली टीम में काम कैसे बांटेंगे?","skill|strength|experience","delegate|assign|support","check in|monitor|feedback"),
("Judgment","How would you challenge a proposed solution respectfully?","ప్రతిపాదించిన solution ని గౌరవంగా ఎలా ప్రశ్నిస్తారు?","प्रस्तावित solution पर सम्मानपूर्वक सवाल कैसे करेंगे?","evidence|data|reason","respect|listen|discuss","alternative|test|decision")]}
# The language-specific vocabulary is inserted into technical prompts, not merely a badge.
TECH_FOCUS = {
"Python": [("list and tuple","dictionary lookups","exceptions","comprehensions","modules"),
           ("generators","decorators","shallow and deep copies","context managers","unit tests"),
           ("asyncio","memory profiling","threading and multiprocessing","type hints","dependency isolation")],
"Java": [("classes and objects","arrays and ArrayList","exceptions","interfaces","packages"),
         ("HashMap","generics","equals and hashCode","try-with-resources","JUnit tests"),
         ("thread pools","garbage collection","concurrent collections","streams performance","dependency configuration")],
"C": [("pointers","arrays","structs","functions","header files"),
      ("malloc and free","pointer arithmetic","stack and heap","buffer bounds","separate compilation"),
      ("undefined behavior","memory ownership","thread synchronization","profiling","portable interfaces")],
"C++": [("references and pointers","std::vector","classes","functions","namespaces"),
        ("RAII","smart pointers","templates","copy and move semantics","exception safety"),
        ("object lifetimes","concurrency","iterator invalidation","allocator trade-offs","profiling")],
"JavaScript": [("let and const","arrays and objects","functions","DOM events","modules"),
               ("closures","promises","async and await","array methods","error handling"),
               ("event loop","memory leaks","concurrency limits","prototype chains","performance profiling")],
"SQL": [("primary keys","WHERE filters","INNER JOIN","NULL values","ORDER BY"),
        ("GROUP BY and HAVING","LEFT JOIN","indexes","subqueries","transactions"),
        ("window functions","query execution plans","transaction isolation","composite indexes","deadlocks")]}
TECH_FORMATS = {
"beginner": [
("Explain {x} with a small example in {p}.","{p} లో {x} గురించి చిన్న ఉదాహరణతో చెప్పండి.","{p} में {x} छोटे उदाहरण से समझाएं।"),
("When would you use {x} in {p}?","{p} లో {x} ఎప్పుడు ఉపయోగిస్తారు?","{p} में {x} कब उपयोग करेंगे?"),
("Describe how {x} works in {p} and a common mistake.","{p} లో {x} ఎలా పనిచేస్తుంది? సాధారణ తప్పు ఏమిటి?","{p} में {x} कैसे काम करता है और सामान्य गलती क्या है?"),
("Compare two ways to use {x} in {p}.","{p} లో {x} వాడే రెండు పద్ధతులను పోల్చండి.","{p} में {x} के दो तरीकों की तुलना करें।"),
("Show how you would organize a small {p} project using {x}.","{x} ఉపయోగించి చిన్న {p} project ఎలా చేస్తారు?","{x} से छोटा {p} project कैसे व्यवस्थित करेंगे?")],
"intermediate":[
("Explain when {x} helps in {p}, including a trade-off.","{p} లో {x} ఎప్పుడు ఉపయోగపడుతుంది? పరిమితి చెప్పండి.","{p} में {x} कब मदद करता है? सीमा बताएं।"),
("Describe a realistic use case and failure mode for {x} in {p}.","{p} లో {x} ఉపయోగం, సమస్య ఉదాహరణ చెప్పండి.","{p} में {x} का उपयोग और संभावित विफलता बताएं।"),
("Compare approaches involving {x} in {p}.","{p} లో {x} కి సంబంధించిన పద్ధతులను పోల్చండి.","{p} में {x} के तरीकों की तुलना करें।"),
("How would you diagnose a bug involving {x} in {p}?","{p} లో {x} bug ని ఎలా గుర్తిస్తారు?","{p} में {x} से जुड़ा bug कैसे पहचानेंगे?"),
("How would you test correctness of {x} in {p}?","{p} లో {x} సరైనదో ఎలా పరీక్షిస్తారు?","{p} में {x} की शुद्धता कैसे जांचेंगे?")],
"advanced":[
("Design a robust {p} component using {x}. Explain trade-offs.","{x} తో బలమైన {p} component design చేసి trade-offs చెప్పండి.","{x} से मजबूत {p} component डिज़ाइन करें और trade-offs बताएं।"),
("How would you investigate performance involving {x} in {p}?","{p} లో {x} performance ని ఎలా పరిశీలిస్తారు?","{p} में {x} की performance कैसे जांचेंगे?"),
("Explain an important correctness risk with {x} in {p} and prevention.","{p} లో {x} సమస్య, నివారణ వివరించండి.","{p} में {x} की correctness का जोखिम और बचाव बताएं।"),
("Compare two design options involving {x} in {p} under load.","load ఉన్నప్పుడు {p} లో {x} design పద్ధతులను పోల్చండి.","load में {p} के {x} से जुड़े दो designs की तुलना करें।"),
("How would you verify and maintain a {p} system that relies on {x}?","{x} ఆధారిత {p} system ని ఎలా test చేసి maintain చేస్తారు?","{x} पर निर्भर {p} system की जांच और रखरखाव कैसे करेंगे?")]}
# Coding exercises: problem statements and topic-specific rubric cues, not executable tests.
CODING = {
"beginner":[
("Reverse a string","Reverse a string without a built-in reverse method.","built-in reverse లేకుండా string ను reverse చేయండి.","built-in reverse के बिना string उलटें।","loop|iterate","index|two pointers|character","return|result"),
("Palindrome","Check whether a string is a palindrome.","string palindrome అవునో కాదో చూడండి.","जांचें कि string palindrome है या नहीं।","compare|reverse","left|right|index","true|false|return"),
("Maximum","Find the maximum number in a nonempty array.","ఖాళీ కాని array లో గరిష్ఠ సంఖ్యను కనుగొనండి.","nonempty array में अधिकतम संख्या खोजें।","max|largest","loop|iterate","compare|if"),
("Frequency","Count occurrences of a target value in an array.","array లో target ఎన్ని సార్లు వచ్చిందో లెక్కించండి.","array में target की संख्या गिनें।","count|counter","loop|iterate","equal|==|compare"),
("Even numbers","Return the even integers from a list.","list లో even integers ను return చేయండి.","list से even integers लौटाएं।","loop|iterate|filter","modulo|%|remainder","append|return|result"),
("Sum","Compute the sum of all integers in an array without a built-in sum.","built-in sum లేకుండా array మొత్తం లెక్కించండి.","built-in sum के बिना array का योग निकालें।","sum|total","loop|iterate","add|+=|result"),
("Factorial","Compute the factorial of a nonnegative integer.","nonnegative integer factorial లెక్కించండి.","nonnegative integer का factorial निकालें।","multiply|product|*","loop|recursion","zero|0|base"),
("Distinct","Return the distinct values of a list, preserving first occurrence order.","మొదటి క్రమంలో list unique values return చేయండి.","पहले क्रम में list की unique values लौटाएं।","set|seen","loop|iterate","append|result|order"),
("FizzBuzz","For 1 through n, output Fizz for multiples of 3, Buzz for 5, both for 15.","1 నుంచి n వరకు 3,5,15 multiples కోసం FizzBuzz రాయండి।","1 से n तक 3,5,15 के लिए FizzBuzz लिखें।","modulo|%","15|both","loop|iterate"),
("Count vowels","Count the vowels in an English string, ignoring case.","case పట్టించుకోకుండా English string vowels లెక్కించండి.","case की परवाह बिना English string में vowels गिनें।","aeiou|vowel","lower|case","count|loop")],
"intermediate":[
("Two sum","Find indices of two distinct numbers that sum to a target.","target sum అయ్యే రెండు భిన్న indices కనుగొనండి.","target sum वाले दो अलग indices खोजें।","map|dictionary|hash","target|complement","index|return"),
("Binary search","Implement binary search on an ascending sorted array; return -1 if missing.","sorted array లో binary search చేసి లేకపోతే -1 return చేయండి.","sorted array में binary search करें; न मिलने पर -1 लौटाएं।","mid|middle","low|left|high|right","log|while|return"),
("Anagrams","Check whether two strings are anagrams, ignoring case.","case పట్టించుకోకుండా రెండు strings anagrams అవునో చూడండి.","case की परवाह बिना दो strings anagram हैं या नहीं जांचें।","frequency|count|sort","lower|case","compare|equal"),
("Merge arrays","Merge two ascending sorted arrays into one sorted array.","రెండు sorted arrays ను ఒక sorted array గా merge చేయండి.","दो sorted arrays को एक sorted array में merge करें।","pointer|index","compare|merge","remaining|append|result"),
("Balanced brackets","Determine whether parentheses, brackets and braces are balanced.","brackets అన్నీ సరిగ్గా balance అయ్యాయో చూడండి.","जांचें कि सभी brackets संतुलित हैं।","stack","push|pop","match|empty"),
("Longest unique substring","Find the length of the longest substring without repeated characters.","repeat కాని characters ఉన్న longest substring length కనుగొనండి.","बिना दोहराए characters वाले सबसे लंबे substring की लंबाई खोजें।","window|left|right","set|map|seen","max|length"),
("Rotate array","Rotate an array right by k positions.","array ను k స్థానాలు కుడికి rotate చేయండి.","array को k स्थान दाएं rotate करें।","modulo|%","reverse|slice|index","k|length"),
("First unique","Return the first non-repeating character of a string.","మొదటి repeat కాని character ను return చేయండి.","पहला non-repeating character लौटाएं।","count|frequency|map","iterate|loop","first|return"),
("Intervals","Given meeting intervals, detect whether any two overlap.","meeting intervals overlap అవుతున్నాయో గుర్తించండి.","जांचें कि कोई meeting intervals overlap करते हैं।","sort","start|end","compare|overlap"),
("Linked list","Reverse a singly linked list iteratively.","singly linked list ను iterative గా reverse చేయండి.","singly linked list को iterative तरीके से उलटें।","previous|prev","next|current","head|return")],
"advanced":[
("Shortest path","Find shortest distances from a start node in a nonnegative weighted graph.","nonnegative weighted graph లో shortest distances కనుగొనండి.","nonnegative weighted graph में shortest distances खोजें।","dijkstra|priority queue|heap","distance|relax","visited|complexity"),
("Topological sort","Return a valid ordering of tasks with prerequisites, or detect a cycle.","prerequisites ఉన్న tasks order లేదా cycle గుర్తించండి.","prerequisites वाले tasks का order या cycle खोजें।","indegree|dfs","queue|stack","cycle|visited"),
("LRU cache","Design an LRU cache supporting average O(1) get and put.","average O(1) get, put తో LRU cache design చేయండి.","average O(1) get, put वाला LRU cache बनाएं।","hash|map|dictionary","doubly linked|list","evict|capacity"),
("Coin change","Find the minimum coins needed to make an amount or return -1.","amount కోసం కనీస coins లేదా -1 కనుగొనండి.","amount के लिए न्यूनतम coins या -1 खोजें।","dynamic|dp","recurrence|minimum","amount|base"),
("Edit distance","Compute Levenshtein distance between two strings.","రెండు strings మధ్య Levenshtein distance లెక్కించండి.","दो strings की Levenshtein distance निकालें।","dynamic|dp","insert|delete|replace","base|matrix"),
("Median","Find the median of two sorted arrays in logarithmic time.","రెండు sorted arrays median logarithmic time లో కనుగొనండి.","दो sorted arrays का median logarithmic time में खोजें।","partition|binary search","left|right","median|boundary"),
("Union find","Maintain connected components under union and connectivity queries.","union, connectivity queries తో connected components maintain చేయండి.","union और connectivity queries के साथ connected components रखें।","parent|root","path compression","rank|size"),
("Trapping rain water","Compute trapped rain water given nonnegative bar heights.","bar heights ఇచ్చినప్పుడు నిలిచే rain water లెక్కించండి.","bar heights से जमा rain water निकालें।","two pointers|stack","max|height","water|sum"),
("Streaming median","Maintain the running median of integers arriving one at a time.","ఒక్కొక్క integer వచ్చినప్పుడు running median maintain చేయండి.","आते हुए integers का running median रखें।","heap|priority queue","balance","median|size"),
("LRU concurrency","Describe and implement synchronization for concurrent cache access.","concurrent cache access కి synchronization అమలు చేయండి.","concurrent cache access के लिए synchronization लागू करें।","lock|mutex|atomic","shared|race","test|deadlock|invariant")]}
SQL = {
"beginner":[("Filter","List employees with salary above 50000.","select|from","where|>","salary"),("Sort","List employees sorted by salary descending.","select|from","order by","desc"),("Count","Count all employees.","select","count","from"),("Distinct","List unique department IDs.","select","distinct","department"),("Range","Find salaries between 30000 and 60000 inclusive.","select","between|>=|<=","salary"),("Null","Find employees with no department ID.","select","is null","department"),("Pattern","Find names beginning with A.","select","like","a%"),("Average","Compute the average salary.","select","avg","salary"),("Projection","Return only employee name and salary.","select","name","salary"),("Group","Count employees per department.","count","group by","department")],
"intermediate":[("Inner join","List employee names and their matching department names.","join","on","department"),("Left join","List all departments and any matching employees.","left join","on","department"),("Having","Find departments with at least five employees.","group by","count","having"),("Subquery","List employees earning above the overall average.","avg","select","where"),("Duplicate","Find duplicated employee names.","group by","having","count"),("Max group","Return maximum salary per department.","max","group by","department"),("SQL case","Label salaries below 50000 as low, all others as high.","case","when","else"),("Not exists","Find departments without employees.","not exists|left join","department","null|select"),("Second salary","Find the second-highest distinct salary.","distinct|dense_rank|max","salary","order by|where"),("Safe update","Update only employee ID 7 to salary 60000.","update","set","where")],
"advanced":[("Rank","Return the top two distinct salary ranks within each department.","dense_rank","partition by","order by"),("Running total","Compute running salary sum ordered by employee ID.","sum","over","order by"),("Window average","Show each employee salary alongside department average.","avg","over","partition by"),("Recursive hierarchy","With Org(id, manager_id), list all descendants of ID 1.","recursive","union all","join"),("Transaction","Transfer funds between Accounts(id,balance) atomically; explain rollback.","transaction|begin","update","rollback|commit"),("Index","Propose an index for frequent department and salary range filters; explain ordering.","index","department","salary"),("Deduplicate","Identify duplicated names and keep lowest employee ID per name using row_number.","row_number","partition by","order by"),("Isolation","Explain a query strategy to prevent lost updates to a balance.","transaction","lock|for update|serializable","update"),("Anti join","Find all departments with no employees earning over 50000.","not exists|left join","salary","department"),("Optimization","Explain how to inspect and improve a slow employee/department join.","explain","index","join")]}
def groups(v):
    return [x.split("|")[0].replace("_"," ").capitalize()+"|"+x for x in v]

def extra_hr(level):
    return [q("hnew"+level+str(i),"hr",level,topic,en,te,hi,groups((a,b,c)),
              "Use a specific example, your own action and a result.")
            for i,(topic,en,te,hi,a,b,c) in enumerate(HR_EXTRA[level])]

def technical(level, program):
    core = [item for item in QUESTIONS if item.track=="technical" and item.level==level]
    idx = list(LEVELS).index(level)
    extras=[]
    for i,(topic,formats) in enumerate(zip(TECH_FOCUS[program][idx],TECH_FORMATS[level])):
        prompts=[f.format(x=topic,p=program) for f in formats]
        # Concept group is intentionally broad and explicitly labeled heuristic.
        aliases = [w for w in topic.split() if len(w)>2 and w.lower() not in ("and","with","the")]
        if not aliases: aliases=[topic]
        extras.append(q("tlang"+level+str(i),"technical",level,topic,*prompts,
                        ["Topic vocabulary|"+"|".join(aliases),
                         "Explanation|because|example|use|when|ఉదాహరణ|उदाहरण",
                         "Trade-off or verification|test|error|risk|compare|performance|trade-off|result"],
                        "Explain the topic in the selected language, with an example and a limitation."))
    return extras+core

def coding(level, program):
    result=[]
    if program=="SQL":
        schema="Employees(id, name, department_id, salary), Departments(id, name)."
        for i,(topic,task,a,b,c) in enumerate(SQL[level]):
            en=f"Write SQL for this task and explain it. {schema} {task}"
            te=f"SQL query రాసి వివరించండి. {schema} {task}"
            hi=f"SQL query लिखें और समझाएं। {schema} {task}"
            result.append(q("sql"+level+str(i),"coding",level,topic,en,te,hi,groups((a,b,c)),
                            "Explain the query, assumptions, nulls/duplicates if relevant, and test cases. SQL is not executed."))
    else:
        for i,(topic,en,te,hi,a,b,c) in enumerate(CODING[level]):
            result.append(q("code"+level+str(i),"coding",level,topic,
                            f"In {program}, write code or pseudocode: {en}",
                            f"{program} లో code లేదా pseudocode రాయండి: {te}",
                            f"{program} में code या pseudocode लिखें: {hi}",
                            groups((a,b,c)), "Explain the approach, edge cases and complexity. Code is not executed."))
    return result

def select_questions(track, level, count, program):
    if track not in TRACKS or level not in LEVELS or count not in COUNTS or program not in PROGRAMMING:
        raise ValueError("Unsupported interview setup.")
    hr=[item for item in QUESTIONS if item.track=="hr" and item.level==level]+extra_hr(level)
    tech=technical(level,program)
    code=coding(level,program)
    if track=="mixed":
        seq=[item for items in zip(hr,tech,code) for item in items]
    else:
        seq={"hr":hr,"technical":tech,"coding":code}[track]
    return seq[:count]
