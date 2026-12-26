const get = id => document.getElementById(id);
let ready = false;

function add(parent, tag, text) {
  const element = document.createElement(tag);
  element.textContent = text;
  parent.append(element);
  return element;
}

function busy(message) {
  get("status").textContent = message;
  for (const control of document.querySelectorAll("button, select")) {
    control.disabled = Boolean(message);
  }
  get("send").disabled = !ready || Boolean(message);
}

async function request(url, body) {
  const response = await fetch(url, {method: "POST", body});
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail);
  return result;
}

function clearChat() {
  get("messages").replaceChildren();
  get("intro").hidden = false;
  get("question").value = "";
}

async function load(demo) {
  const data = new FormData();
  if (!demo) {
    for (const file of get("files").files) data.append("files", file);
  }
  const ai = get("mode").selectedIndex === 1;
  busy("Indexing documents…");
  try {
    const result = await request("/load?demo=" + demo + "&ai=" + ai, data);
    ready = true;
    clearChat();
    get("title").textContent = get("mode").value;
    get("list").replaceChildren();
    for (const name of result.files) add(get("list"), "div", "▤  " + name);
    get("count").textContent = result.count + " passages indexed";
    get("examples").hidden = !demo;
    get("tip").textContent = demo ? "Try a sample question" : "Your files are ready. Ask a specific question.";
    busy("");
  } catch (error) {
    busy("");
    get("status").textContent = error.message;
  }
  get("files").value = "";
}

function showAnswer(result) {
  const card = add(get("messages"), "article", "");
  add(card, "strong", "DocuMind");
  add(card, "p", result.answer);
  for (const item of result.sources) {
    const source = add(card, "details", "");
    add(source, "summary", item.file + " · " + item.location);
    add(source, "p", item.text);
  }
  const rating = add(card, "small", result.ms + " ms · Was this useful?");
  for (const vote of ["Yes", "No"]) {
    add(card, "button", vote).onclick = () => {
      rating.textContent = result.ms + " ms · Your rating — " + vote;
    };
  }
  get("chat").scrollTop = get("chat").scrollHeight;
}

document.querySelector("form").onsubmit = async event => {
  event.preventDefault();
  const question = get("question").value.trim();
  if (!question || get("send").disabled) return;
  get("intro").hidden = true;
  busy("Searching…");
  try {
    const result = await request("/ask?question=" + encodeURIComponent(question));
    add(get("messages"), "p", question).className = "user";
    showAnswer(result);
    get("question").value = "";
    busy("");
  } catch (error) {
    busy("");
    get("status").textContent = error.message;
  }
};

get("mode").onchange = () => {
  get("hint").textContent = "Load files again to apply this mode. Local AI needs both Ollama models.";
};
get("upload").onclick = () => get("files").click();
get("files").onchange = () => load(false);
get("demo").onclick = () => load(true);
get("clear").onclick = clearChat;
for (const button of document.querySelectorAll("#examples button")) {
  button.onclick = () => {
    get("question").value = button.textContent;
    document.querySelector("form").requestSubmit();
  };
}

get("save").onclick = () => {
  const history = [];
  for (const message of get("messages").children) {
    if (message.className === "user") {
      history.push("Q: " + message.textContent);
    } else {
      history.push("A: " + message.querySelector("p").textContent);
      for (const source of message.querySelectorAll("summary")) history.push(source.textContent);
      history.push(message.querySelector("small").textContent + "\n");
    }
  }
  if (!history.length) return;
  const file = new Blob([history.join("\n")], {type: "text/plain;charset=utf-8"});
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = "DocuMind-chat.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
