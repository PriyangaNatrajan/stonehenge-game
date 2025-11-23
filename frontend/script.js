const API = "http://127.0.0.1:5000";
const state = {
  side: 1,
  possible_moves: [],
  turn: 'Player 1',
  ai: false,
  aiStrategy: 'rough_outcome_strategy'
};

const el = {
  sideInput: document.getElementById('sideInput'),
  aiToggle: document.getElementById('aiToggle'),
  newBtn: document.getElementById('newBtn'),
  boardWrap: document.getElementById('boardWrap'),
  status: document.getElementById('status'),
  moves: document.getElementById('moves')
};

function setStatus(t){ el.status.textContent = t; }
function setMoves(arr){
  el.moves.innerHTML = '';
  if(!arr || arr.length === 0){
    el.moves.textContent = '—';
    return;
  }
  arr.forEach(m=>{
    const chip = document.createElement('div');
    chip.className = 'chip';
    chip.textContent = m;
    el.moves.appendChild(chip);
  });
}
el.sideInput.addEventListener('change', e=>{
  let v = Number(e.target.value);
  if(v < 1) v = 1;
  if(v > 5) v = 5;
  e.target.value = v;
  state.side = v;
});
el.aiToggle.addEventListener('change', e=>{
  state.ai = e.target.checked;
});
el.newBtn.addEventListener('click', newGame);
async function newGame(){
  setStatus("Loading new board…");
  try {
    const res = await fetch(`${API}/api/stonehenge/new?side=${state.side}`);
    const json = await res.json();
    applyState(json);
    setStatus("Ready — make a move.");
  } catch(e){
    console.error(e);
    setStatus("Error contacting server.");
  }
}
async function makeMove(move){
  setStatus(`Playing move ${move}…`);
  const body = {
    side: state.side,
    move: move,
    aiStrategy: state.ai ? state.aiStrategy : null
  };
  try{
    const res = await fetch(`${API}/api/stonehenge/move`, {
      method:"POST",
      headers:{ "Content-Type":"application/json" },
      body: JSON.stringify(body)
    });
    const json = await res.json();
    applyState(json);
  }catch(e){
    console.error(e);
    setStatus("Move failed.");
  }
}
function applyState(json){
  state.possible_moves = json.possible_moves || [];
  state.turn = json.turn || "Player 1";
  renderBoard();
  setMoves(state.possible_moves);
  if(json.status) setStatus(json.status);
}
function renderBoard(){
  const wrap = el.boardWrap;
  wrap.innerHTML = "";
  const cells = state.possible_moves;
  const cols = Math.max(3, state.side + 1);
  const rows = Math.ceil(cells.length / cols);
  const hexR = 32;
  const dx = hexR * 1.75;
  const dy = Math.sqrt(3) * hexR / 2;
  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("viewBox", `0 0 ${cols * dx + 120} ${rows * dy * 2 + 120}`);
  svg.setAttribute("width", "100%");
  svg.setAttribute("height", "100%");
  cells.forEach((label, i)=>{
    const r = Math.floor(i / cols);
    const c = i % cols;
    const cx = 60 + c * dx + (r % 2 ? dx / 2 : 0);
    const cy = 60 + r * dy * 2;
    const pts = [];
    for(let k=0;k<6;k++){
      let a = (Math.PI/180) * (60*k - 30);
      pts.push(`${cx + hexR*Math.cos(a)},${cy + hexR*Math.sin(a)}`);
    }
    const poly = document.createElementNS(svgNS,'polygon');
    poly.setAttribute('points', pts.join(' '));
    poly.setAttribute('class','hex available');
    poly.dataset.label = label;

    poly.addEventListener('click', ()=>{
      if(state.possible_moves.includes(label)){
        makeMove(label);
      }
    });
    const text = document.createElementNS(svgNS,'text');
    text.setAttribute('x', cx);
    text.setAttribute('y', cy+5);
    text.setAttribute('text-anchor', 'middle');
    text.setAttribute('font-size', '14');
    text.setAttribute('font-family', 'monospace');
    text.textContent = label;

    svg.appendChild(poly);
    svg.appendChild(text);
  });

  wrap.appendChild(svg);
}
newGame();
