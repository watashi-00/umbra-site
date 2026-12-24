export const repoUrl = "https://github.com/watashi-00/umbra";

export const cards = [
  {
    accent: "Standalone",
    rest: " first",
    body: `Umbra runs on its own and embeds anywhere Lua embeds. It is not tied
        to a single product: <a href="https://github.com/watashi-00/Aither">Aither</a>
        is one optional consumer, not the owner of the language.`,
  },
  {
    accent: "Measured",
    rest: ", not claimed",
    body: `No optimization lands on intuition. Each change is profiled, proven
        on the same benchmark protocol as the stock build, and reverted if the
        number does not move.`,
  },
  {
    accent: "General",
    rest: " additions",
    body: `Native additions are designed as general mechanisms, transport,
        capabilities, frozen tables, that any project can adopt, never as
        private hooks for one application.`,
  },
];

export const statusPanels = [
  {
    title: "True today",
    warn: false,
    items: [
      `Base pinned to the exact upstream Lua <code>5.5.1</code> commit,
          byte-identical sources, verified against the official tarball.`,
      `Builds and caches proven in CI on Linux, Windows and macOS
          release pipelines, including a self-built Windows DLL.`,
      `Stock Lua stays fully supported by consumers. Umbra is the
          optional performance path, never a requirement to run.`,
    ],
  },
  {
    title: "Not yet",
    warn: true,
    items: [
      `No language changes have landed. Syntax and semantics are still
          exactly Lua 5.5.1.`,
      `No published binaries and no performance numbers to quote.
          When numbers exist, they will come with the protocol that made them.`,
      `No new name in the binary yet: it still reports itself as Lua,
          because today that is what it is.`,
    ],
  },
];

export const roadmap = [
  {
    step: "Step 1 · done",
    title: "Proven base",
    body: `Fork pinned to stock 5.5.1, cached builds, green CI on every
        platform, so any future failure is ours, not the base. Stock
        5.5.1 stays the default in consumer builds until Aither 1.0.0
        ships; language changes come only after that.`,
  },
  {
    step: "Step 2",
    title: "Profile the boundary",
    body: `Measure where embedded Lua actually spends time: table shapes,
        string keys, boundary conversion, GC pauses.`,
  },
  {
    step: "Step 3",
    title: "Internal optimization",
    body: `Same semantics, faster internals. Frozen tables, interned keys,
        enum codes, proven on the identical benchmark.`,
  },
  {
    step: "Step 4",
    title: "Native surface",
    body: `General mechanisms such as integrated transport and capabilities,
        opt-in, with a stock-compatible fallback path.`,
  },
];

export const heroCode = `<span class="com">-- plain Lua, running on Umbra</span>
<span class="kw">local</span> points = {}
<span class="kw">for</span> i = <span class="num">1</span>, <span class="num">5</span> <span class="kw">do</span>
  points[i] = { x = i, y = i * i }
<span class="kw">end</span>

<span class="kw">local function</span> total(list)
  <span class="kw">local</span> sum = <span class="num">0</span>
  <span class="kw">for</span> _, p <span class="kw">in</span> ipairs(list) <span class="kw">do</span>
    sum = sum + p.y
  <span class="kw">end</span>
  <span class="kw">return</span> sum
<span class="kw">end</span>

print(<span class="str">"total:"</span>, total(points))
<span class="com">-- total: 55</span>`;

export const installCode = `git clone \\
  https://github.com/watashi-00/umbra.git umbra
<span class="kw">cd</span> umbra
git checkout \\
  7579fc9d7ed90240487251dfb69168f8e64e9294

cc -O2 -std=c99 -DLUA_USE_LINUX \\
  -o umbra onelua.c -lm -ldl

./umbra -v
<span class="com"># Lua 5.5.1  Copyright (C) 1994-2026 Lua.org, PUC-Rio</span>`;
