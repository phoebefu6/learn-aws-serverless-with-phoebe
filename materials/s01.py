"""Session 1: what a Lambda function receives and returns, checking a request, time and memory."""
from pagelib import *

# 1: the round trip
f1 = fig("sa", 300, "The patient taps Book. API Gateway turns the web request into an event and calls the booking function. The function returns a status code and a body. API Gateway turns that into the answer the patient sees.",
 "your code only sees the event, and only its reply gets back to the patient",
 R(30,104,150,76)+R(300,104,190,76,C["soft"])+R(640,104,200,76,C["warm"])
 +A("sa","M184 126 L294 126")+A("sa","M494 126 L634 126")+A("sa","M634 160 L496 160")+A("sa","M294 160 L186 160"),
 T("saH",46,136,"Patient")+T("saS",46,157,'taps "Book"')
 +T("saH",316,136,"API Gateway")+T("saS",316,157,"the public web address")
 +T("saH",656,136,"Booking function")+T("saS",656,157,"lambda_handler")
 +T("saA",196,112,"REQUEST")+T("saA",206,186,"ANSWER")+T("saA",540,112,"EVENT")+T("saA",540,186,"REPLY")
 +T("saS",500,62,"a dict: the route, headers,")+T("saS",500,80,"and the body as text")
 +T("saS",500,216,"a dict: statusCode, headers,")+T("saS",500,234,"and the body as text")
 +T("saS",30,278,"No server to look after. The function runs when a request comes in."))

# 2: checks in order
gates = [("Right route?","404"),("Readable?","400"),("Complete?","400"),("Slot free?","409")]
s = t = ""
for i,(q,code) in enumerate(gates):
    x = 30+i*170
    s += R(x,70,126,56,C["soft"])+A("sb",f"M{x+130} 98 L{x+165} 98")+A("sb",f"M{x+63} 130 L{x+63} 172")+R(x,178,126,50)
    t += T("sbH",x+14,103,q)+T("sbH",x+14,200,code)+T("sbS",x+14,218,["not found","send JSON","fix these","slot is taken"][i])
f2 = fig("sb", 282, "Four checks in a row: the right route, a readable body, complete details, a free slot. Each one that fails gives its own answer: 404, 400, 400 or 409. A request that passes all four gets 200.",
 "check the cheap things first, and stop at the first one that fails",
 s+R(710,70,140,56,C["warm"]),
 T("sbA",30,48,"YES: GO RIGHT.  NO: ANSWER NOW AND STOP.")+t+T("sbH",726,94,"200")+T("sbS",726,113,"slot is free")
 +T("sbS",30,262,"The patient always gets an answer they can act on."),17)

# 3: first start and reuse
f3 = fig("sc", 250, "Two requests on one time line. The first request waits while Lambda loads the code and runs everything outside the handler, then the handler runs. The second request uses the same copy, so only the handler runs.",
 "code outside the handler runs once for each copy, not once for each patient",
 R(30,78,170,60,C["soft"])+R(204,78,190,60,C["soft"])+R(398,78,120,60,C["warm"])+R(640,78,120,60,C["warm"])
 +f'<path d="M524 108 L634 108"{DASH}/>'+A("sc","M30 186 L836 186"),
 T("scA",30,56,"FIRST REQUEST: A COLD START")+T("scA",640,56,"NEXT REQUEST")
 +T("scH",44,104,"Get ready")+T("scS",44,123,"load your code")+T("scH",218,104,"Outside the handler")+T("scS",218,123,"read the list of slots")
 +T("scH",412,104,"Handler")+T("scS",412,123,"answer 1")+T("scH",654,104,"Handler")+T("scS",654,123,"answer 2")+T("scS",536,98,"copy waits")
 +T("scS",30,210,"time")+T("scS",30,236,"Good to keep outside: settings and connections. Never keep one patient's details there. The next patient uses the same copy."),19)

EVENT = '''{
  "routeKey": "POST /bookings",
  "isBase64Encoded": false,
  "body": "{\\"patient_id\\": \\"P-1042\\", \\"clinic\\": \\"Harbour Street\\", ...}"
}'''
desc = "Session 1 of 6. Write the function behind a Book button: read the request, check it, answer clearly, and choose its memory and time limit. Ends with a 25-minute Python drill."
body = intro('Brackenhall Clinics is a constructed example: four clinics that still take most bookings by phone. The director wants a "Book" button on the website by spring. The IT manager does not want another server to look after. You suggest one small function that runs only when a patient taps the button.',
 "A tested Python function that answers ten different requests correctly, including broken ones, and a reason for its memory and time settings.")

body += part(1, "developing code for AWS Lambda", "What goes in, what comes out", 5, f"""<p class="lede">AWS Lambda runs your function when something happens, such as a patient tapping "Book". The function gets one input, called the event, and returns one reply. Between the website and your function sits API Gateway, which gives the function a web address.</p>
{f1}
{card("live","The three lines that matter",2,tbl(("In the code","What it means","Easy to get wrong"),[
("lambda_handler(event, context)","Lambda calls this function once for each request","It needs both arguments, even if you use only one"),
('event["body"]',"What the patient sent, as text","It is not a dict yet. Turn it from JSON text into data first"),
('return {"statusCode": 200, ...}',"The answer for the patient","The body must be turned back into JSON text")])+"<p><code>context</code> tells you about this run, such as its request ID. You will use it in session 5 to follow a request through the logs.</p>"," open")}
{card("self","A shortcut that hides mistakes",2,"<p>API Gateway can fill in the gaps. If your function returns valid JSON without a <code>statusCode</code>, it assumes 200 and sends your data as the body.</p><p>That means a reply like <code>{&quot;error&quot;: &quot;slot is not free&quot;}</code> reaches the website as a success. Always set the status code yourself.</p><p>This is how an HTTP API behaves with event format 2.0, the format in the drill.</p>")}
{card("self","Lambda or something else?",2,"<p>Lambda suits short jobs that come and go, like a booking. One run can last up to 30 minutes, but an HTTP API waits only 30 seconds for an answer. A job that runs all day fits a container or a server better.</p><p>"+lk("learn-aws-with-phoebe","AWS for data and AI teams")+" compares the two in session B5.</p>")}
""")

body += part(2, "APIs with validation, and clear errors", "Check first, then answer", 5, f"""<p class="lede">Anyone can send anything to a public web address: an empty form, an old date format, a line of broken text. Check each request before you use it, and tell the sender what to do next.</p>
{f2}
{card("live","Choose the number, then the words",3,tbl(("Status","Say it when","What the patient can do"),[
("200","It worked","Nothing, all done"),("400","The request is wrong or incomplete","Fix it and send it again"),("404","There is nothing at this address","Go back to the booking page"),
("409","The request is fine, but the slot is taken","Choose another time"),("500 or 502","Your code failed","Nothing. This one is yours to fix")])+"<p>List every problem at once. Nobody likes to fix one field, send the form, and hear about the next.</p>")}
{real("A crash gives the patient no help.","If your function fails, API Gateway answers &quot;Internal Server Error&quot; and nothing more. It does not try again. The reason is only in your logs, so expect bad input and answer it yourself.")}
{card("self","Do not catch everything",2,"<p>It is tempting to wrap the whole function in one <code>try</code> and answer 200 or 400 whatever happens. Then real bugs look like patient mistakes, and nobody hears about them.</p><p>Catch what you expect, such as text that is not JSON. Let the rest fail, so that it shows up in the logs and in your error count.</p><p>Never put the internal error text in the reply. It can show table names, file paths or patient details.</p>")}
""")

body += part(3, "Lambda memory, timeout and start-up", "Give it enough memory and time", 5, f"""<p class="lede">Lambda has two settings you should always choose yourself. Memory also decides how much processor the function gets. The time limit stops a function that runs too long. The defaults are small: 128 MB and 3 seconds.</p>
<p><strong>Try it.</strong> The booking function starts with the default settings, and patients get no answer. Find the setting that is fast without costing much more.</p>
<div class="lp-box" id="memory-lab"></div>
<p>At 128 MB the function needs 4.27 seconds, so the 3-second limit stops it. At 1,024 MB it takes 0.64 seconds, and one million bookings cost about $1.75 more than letting the 128 MB version finish. Measure your own function before you choose.</p>
{f3}
{card("live","What to put outside the handler",1,"<p>Code outside <code>lambda_handler</code> runs when a new copy of the function starts. The copy then stays ready and is used again, so put slow setup there: settings, connections, files that do not change.</p><p>Do not count on it. A copy can disappear at any time, and two patients at the same moment get two copies. Anything you must keep belongs in a database, which is session 2.</p>")}
{card("self","Is a cold start a problem?",2,"<p>A cold start is the extra wait when Lambda has to prepare a new copy. AWS says it typically happens in under 1% of requests. You pay for that time too.</p><p>First, load less: fewer libraries and less setup. If a rare slow answer is still too slow, provisioned concurrency keeps copies ready for you, at an extra cost.</p>")}
{card("self","Where the numbers come from",2,"<p>One million requests cost $0.20, and each GB of memory costs $0.0000166667 a second, in US East (N. Virginia). At 1,769 MB a function has one full processor. These come from AWS's pages, read on 2026-12-25.</p><p>The work inside the function is constructed: 0.3 seconds of computing on one full processor, and 0.12 seconds of waiting for other services. The prices leave out Lambda's free monthly allowance, start-up time, and API Gateway, which has its own price.</p>")}
""")

body += drill(1, 'Write the function behind "Book"', 'The website team sends you ten sample requests. Two are good. The other eight are what real life sends: missing details, broken text, a slot that is gone. Write a function that gives each one the right answer. Work without AI the first time.', [
 step("<strong>Look before you code (3 min).</strong> Open <code>starter/session-01/events.json</code>. Find the body in the first request, and notice that it is text inside text. For each of the ten, guess the status code and write it down.", "★ The parts you need from an event", EVENT),
 fails(1),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (17 min).</strong> Start with <code>reply</code> and <code>is_free</code>, which are short. Leave <code>lambda_handler</code> for last: it only calls the other four, in the right order.", "★ The five functions", """read_body(event)              the body as a dict, or None if you cannot read it
problems(booking)             everything wrong with it, as a list
is_free(free, clinic, slot)   is this slot free at this clinic?
reply(status, data)           the answer in the shape API Gateway needs
lambda_handler(event, context) check, then answer"""),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code> and compare it with your ten guesses.", "★ What you should see", "@@REPORT@@"),
 step("<strong>Explain it to the website team (3 min).</strong> Out loud: what must they send, which answers can they get, and what should the page show for each one? Then stop the timer."),
], tip("One good answer.", '"Send the patient ID, the clinic and the slot as JSON to POST /bookings. On 200, say the slot is free. On 400, show our list of problems next to the form. On 409, keep the details and ask for another time. On anything that starts with 5, apologise and give the phone number, because that one is our fault."')
 + answer(1, "def read_body")
 + card("self","Stretch: find the gap",5,"<p>Send the good request twice in a row. Both times the answer is &quot;slot is free&quot;, because the function never saves anything.</p><p>Now try the quick fix: after a good request, remove the slot from <code>FREE</code>. On your Mac it works. On AWS it would not, because each copy of the function has its own <code>FREE</code>, and a new copy starts with the old list.</p><p>Undo the quick fix. In session 2 you solve this properly, with one table that every copy shares.</p>"))

body += ending(1,
 ["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.",
  "<strong>Do it once with an AI assistant.</strong> Check whether it lists every problem at once, and what it does with a body that is a list.",
  "<strong>Look at a form you use at work.</strong> Send it empty, then with a wrong date. Write down what it tells you, and what you would rather see."],
 [(1,"A patient asks for a slot that someone else already has. The request itself is complete. Which status code fits best?",["200, with an error message in the body","409, because it clashes with an existing booking","500, because the booking did not work","404, because the slot was not found"],"The request is fine, but it clashes with what is already booked, and 409 says that. With 200 the website would treat it as a success, and 500 would say that your code is broken."),
  (3,"A function takes 4 seconds at 128 MB, most of it computing. Patients complain. What should you try first?",["Raise the time limit to 30 seconds","Ask patients to try again later","Move the function to another Region","Raise the memory, then measure time and cost"],"More memory also gives the function more processor, so computing gets faster. A longer limit only lets it be slow for longer."),
  (0,"Where should a Lambda function keep the details of the patient it is serving now?",["Inside the handler, for this request only","In a variable outside the handler, to save time","In a file on the function's disk, for next time","In the function's settings"],"The next patient may use the same copy of the function, so anything left outside the handler could reach the wrong person. Details you must keep belong in a database.")],
 [(1,"AWS Developer - Associate exam guide, DVA-C03","Tasks 1.1 and 1.2: APIs with validation, and Lambda memory, timeout and handler; tuning from task 4.3. Read 2026-12-25"),
  (1,"API Gateway: Lambda integrations for HTTP APIs","Event format 2.0, the reply format, and the 30-second limit; read 2026-12-25"),
  (1,"Lambda guide: Python handler, memory, timeout, errors with API Gateway","The two arguments, default settings, one full processor at 1,769 MB, no second try; read 2026-12-25"),
  (1,"Lambda guide: the life of a function, and best practices","Cold starts, code outside the handler, and not keeping user data there; read 2026-12-25"),
  (1,"Lambda pricing","US East (N. Virginia), x86; read 2026-12-25. Check it again before you quote it"),
  (0,"Saving the booking","Named here, taught in session 2"),
  (0,"Putting it on AWS","Taught in session 5 and the AWS lab"),
  (1,"Brackenhall Clinics","Constructed example. The requests, the slots and the function's working time are invented for teaching")],
 [("Event in, reply out","The body is text both ways. Read it from JSON, and write it back to JSON."),
  ("Check in order","Route, readable, complete, free. Stop at the first one that fails."),
  ("400 or 409?","400: fix your request. 409: your request is fine, but it clashes."),
  ("5xx is yours","The patient cannot fix it. The reason belongs in your logs, not in the reply."),
  ("Memory is also speed","More memory brings more processor, up to what your code can use."),
  ("Outside the handler","Setup only. Never a patient's details, never something you must keep.")],
 "A table that never double-books. Your function can say that a slot is free, but it forgets as soon as it answers. Now you save the booking, and make sure that two patients who tap at the same moment cannot both get 09:40.")

import subprocess, sys
report = subprocess.run([sys.executable, "-B", "solution.py"], cwd=ROOT/"starter/session-01", capture_output=True, text=True, check=True).stdout
body = body.replace("@@REPORT@@", esc(report.rstrip()))
shell(1, 'One request, <span class="accent">one function</span>', "A patient taps Book. A small function wakes up, checks the request and answers. This session shows how to write one that gives a clear answer every time, even when the request is broken.", desc, CHIPS, "In and out, check, tune", body, scripts=("s01-live.js",))
