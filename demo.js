// Tool pages: plays "select files → right-click → FilesBolt → action → new file appears" on a loop.
// The scenes come from the figure's data-scenes (JSON). With reduced motion the static picture stays as it is.
(function () {
  var demo = document.querySelector(".demo[data-scenes]");
  if (!demo || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var scenes = JSON.parse(demo.getAttribute("data-scenes"));
  var desk = demo.querySelector(".desk"), list = demo.querySelector(".files");
  var m1 = demo.querySelector(".m1"), m2 = demo.querySelector(".m2"), fb = demo.querySelector(".mi.fb");
  var items = m2.querySelectorAll(".mi"), toast = demo.querySelector(".toast"), editor = demo.querySelector(".editor");
  var tTitle = toast.querySelector("strong"), tSub = toast.querySelector("span");
  var rows = list.querySelectorAll(".frow:not(.head)");
  demo.classList.add("js");
  [m1, m2, toast].forEach(function (el) { el.classList.add("hide"); });
  if (editor) editor.hidden = false;
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  function place(i) {
    var d = desk.getBoundingClientRect(), r = rows[i].getBoundingClientRect();
    var top = Math.round(r.top - d.top + r.height / 2 + 4);
    m1.style.top = top + "px";
    var f = fb.getBoundingClientRect(), m = m1.getBoundingClientRect();
    m2.style.top = (top + (f.top - m.top) - 4) + "px";
  }
  function addRow(spec) {
    var div = document.createElement("div");
    div.className = "frow new";
    div.innerHTML = '<i class="ficon ' + spec[0] + '"></i><span></span><span class="t"></span>';
    div.children[1].textContent = spec[1];
    var tag = document.createElement("em"); tag.className = "tag"; tag.textContent = "New";
    div.children[1].appendChild(tag);
    div.children[2].textContent = spec[2];
    list.appendChild(div);
  }
  async function run(s) {
    var added = list.querySelectorAll(".frow.new");
    added.forEach(function (r) { r.classList.add("gone"); });
    rows.forEach(function (r) { r.classList.remove("on"); });
    await wait(450);
    added.forEach(function (r) { r.remove(); });
    await wait(500);
    for (var i = 0; i < s.sel.length; i++) { await wait(260); rows[s.sel[i]].classList.add("on"); }
    await wait(500);
    place(s.sel[s.sel.length - 1]);
    m1.classList.remove("hide");
    await wait(700);
    fb.classList.add("on");
    m2.classList.remove("hide");
    await wait(600);
    items[s.item].classList.add("on", "pick");
    await wait(700);
    m1.classList.add("hide"); m2.classList.add("hide");
    fb.classList.remove("on"); items[s.item].classList.remove("on", "pick");
    if (s.edit && editor) {
      await wait(250);
      editor.classList.remove("hide");
      await wait(350);
      editor.classList.add("draw");
      await wait(1600);
      var save = editor.querySelector(".ed-save");
      save.classList.add("press"); await wait(160); save.classList.remove("press");
      await wait(250);
      editor.classList.add("hide");
      await wait(300);
      editor.classList.remove("draw");
    } else {
      await wait(300);
    }
    rows.forEach(function (r) { r.classList.remove("on"); });
    s.add.forEach(addRow);
    tTitle.textContent = s.title; tSub.textContent = s.sub;
    toast.classList.remove("hide");
    await wait(2600);
    toast.classList.add("hide");
    await wait(600);
  }
  (async function loop() {
    for (var n = 0; ; n = (n + 1) % scenes.length) {
      while (document.hidden) await wait(500);
      await run(scenes[n]);
    }
  })();
})();
