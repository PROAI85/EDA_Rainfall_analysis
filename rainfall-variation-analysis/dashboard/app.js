(function () {
  "use strict";

  const DATA = window.RAINFALL_DATA;
  const RECORDS = DATA.records;
  const STATES = DATA.states;
  const REG = DATA.regression;
  const METRICS = DATA.metrics;
  const tooltip = document.getElementById("tooltip");

  const filters = {
    state: "ALL",
    month: "ALL",
    category: "ALL",
  };
  let whatIfPct = 0;

  const PBI_PALETTE = [
    "#118dff", "#12239e", "#e66c37", "#6b007b", "#e044a7",
    "#744ec2", "#d9b300", "#d64550", "#197278", "#1aab40",
    "#0284c7", "#4f46e5", "#0d9488", "#db2777"
  ];

  const fmt = (n, d = 2) => Number(n).toLocaleString("en-IN", { minimumFractionDigits: d, maximumFractionDigits: d });
  const fmtSigned = (n, d = 2) => (n >= 0 ? "+" : "") + fmt(n, d);

  function showTip(evt, html) {
    tooltip.innerHTML = html;
    tooltip.style.display = "block";
    tooltip.style.left = Math.min(window.innerWidth - 260, evt.clientX + 12) + "px";
    tooltip.style.top = Math.min(window.innerHeight - 110, evt.clientY + 12) + "px";
  }

  function hideTip() {
    tooltip.style.display = "none";
  }

  function svgEl(tag, attrs = {}, text = null) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    if (text !== null) el.textContent = text;
    return el;
  }

  function getFiltered() {
    return RECORDS.filter((r) => {
      if (filters.state !== "ALL" && r.state_name !== filters.state) return false;
      if (filters.month !== "ALL" && r.month_name !== filters.month) return false;
      if (filters.category !== "ALL" && r.rainfall_category !== filters.category) return false;
      return true;
    });
  }

  function init() {
    const fState = document.getElementById("fState");
    [...new Set(STATES.map((s) => s.state_name))].sort().forEach((name) => {
      fState.add(new Option(name, name));
    });

    fState.addEventListener("change", (e) => {
      filters.state = e.target.value;
      renderAll();
    });
    document.getElementById("fMonth").addEventListener("change", (e) => {
      filters.month = e.target.value;
      renderAll();
    });
    document.getElementById("fCategory").addEventListener("change", (e) => {
      filters.category = e.target.value;
      renderAll();
    });
    document.getElementById("resetAllBtn").addEventListener("click", () => {
      filters.state = "ALL";
      filters.month = "ALL";
      filters.category = "ALL";
      whatIfPct = 0;
      fState.value = "ALL";
      document.getElementById("fMonth").value = "ALL";
      document.getElementById("fCategory").value = "ALL";
      document.getElementById("whatIfSlider").value = "0";
      renderAll();
    });

    document.querySelectorAll(".pbi-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".pbi-tab").forEach((t) => t.classList.remove("active"));
        document.querySelectorAll(".page-section").forEach((s) => s.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(tab.dataset.page).classList.add("active");
      });
    });

    document.getElementById("whatIfSlider").addEventListener("input", (e) => {
      whatIfPct = Number(e.target.value);
      renderPage3();
    });

    renderAll();
  }

  function renderAll() {
    const rows = getFiltered();
    document.getElementById("statusCount").textContent = `(${rows.length.toLocaleString()} rows)`;
    renderPage1(rows);
    renderPage2(rows);
    renderPage3();
  }

  function summarizeByState(rows) {
    const map = new Map();
    rows.forEach((r) => {
      if (!map.has(r.state_name)) map.set(r.state_name, { name: r.state_name, sumA: 0, sumN: 0, cnt: 0, janA: 0, febA: 0 });
      const s = map.get(r.state_name);
      s.sumA += r.actual;
      s.sumN += r.normal;
      s.cnt += 1;
      if (r.month_name === "January") s.janA += r.actual;
      else s.febA += r.actual;
    });
    return [...map.values()].sort((a, b) => b.sumA - a.sumA);
  }

  // ==================== PAGE 1 ====================
  function renderPage1(rows) {
    const stateList = summarizeByState(rows);
    const totalA = rows.reduce((s, r) => s + r.actual, 0);
    const avgN = rows.length ? rows.reduce((s, r) => s + r.normal, 0) / rows.length : 0;

    // 1. State Table with Power BI conditional cell shading
    const tbody = document.querySelector("#p1StateTable tbody");
    tbody.innerHTML = "";
    const maxA = Math.max(1, ...stateList.map((s) => s.sumA));
    stateList.forEach((s) => {
      const tr = document.createElement("tr");
      if (filters.state === s.name) tr.className = "selected";
      const ratio = s.sumA / maxA;
      const cellBg = ratio > 0.6 ? "#fde047" : ratio > 0.25 ? "#fb923c" : "#f87171";
      const cellText = ratio > 0.6 ? "#0f172a" : "#0f172a";
      tr.innerHTML = `
        <td style="background:${cellBg}; color:${cellText};">${s.name}</td>
        <td style="background:${cellBg}; color:${cellText}; text-align:right;">${fmt(s.sumA, 2)}</td>
        <td style="background:#f8fafc; text-align:right;">${fmt(s.sumN / s.cnt, 2)}</td>
      `;
      tr.addEventListener("click", () => {
        filters.state = filters.state === s.name ? "ALL" : s.name;
        document.getElementById("fState").value = filters.state;
        renderAll();
      });
      tbody.appendChild(tr);
    });
    document.getElementById("p1TableTotal").textContent = fmt(totalA, 2);
    document.getElementById("p1TableNormal").textContent = fmt(avgN, 2);

    // 2. Pie Chart (Top 4 states + Others)
    const pieBox = document.getElementById("p1PieChart");
    pieBox.innerHTML = "";
    if (totalA <= 0) {
      pieBox.innerHTML = "<p style='color:#64748b;padding:30px;text-align:center;'>No positive rainfall in selection.</p>";
    } else {
      const top4 = stateList.slice(0, 4).filter((s) => s.sumA > 0);
      const otherSum = stateList.slice(4).reduce((acc, s) => acc + s.sumA, 0);
      const slices = top4.map((s, idx) => ({ label: s.name, val: s.sumA, color: PBI_PALETTE[idx] }));
      if (otherSum > 0) slices.push({ label: "Other States", val: otherSum, color: "#94a3b8" });

      const W = 380, H = 225, cx = 190, cy = 96, R = 74;
      const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;height:auto;display:block" });
      let angle = -Math.PI / 2;
      slices.forEach((sl) => {
        const frac = sl.val / totalA;
        const a = frac * Math.PI * 2;
        const end = angle + a;
        const large = a > Math.PI ? 1 : 0;
        const x1 = cx + R * Math.cos(angle), y1 = cy + R * Math.sin(angle);
        const x2 = cx + R * Math.cos(end), y2 = cy + R * Math.sin(end);
        const d = frac >= 0.999
          ? `M ${cx} ${cy - R} A ${R} ${R} 0 1 1 ${cx - 0.01} ${cy - R} Z`
          : `M ${cx} ${cy} L ${x1} ${y1} A ${R} ${R} 0 ${large} 1 ${x2} ${y2} Z`;
        const path = svgEl("path", { d, fill: sl.color, stroke: "#ffffff", "stroke-width": 1.5, style: "cursor:pointer" });
        path.addEventListener("mousemove", (e) => {
          showTip(e, `<strong>${sl.label}</strong><br>${fmt(sl.val, 2)} mm (${fmt(frac * 100, 2)}%)`);
        });
        path.addEventListener("mouseleave", hideTip);
        svg.appendChild(path);

        const mid = angle + a / 2;
        if (frac >= 0.06) {
          svg.appendChild(
            svgEl(
              "text",
              {
                x: cx + (R + 16) * Math.cos(mid),
                y: cy + (R + 14) * Math.sin(mid),
                "text-anchor": "middle",
                "font-size": 10,
                fill: "#334155",
              },
              `${fmt(frac * 100, 1)}%`
            )
          );
        }
        angle = end;
      });

      // Bottom legend
      let lx = 14, ly = 205;
      slices.forEach((sl) => {
        svg.appendChild(svgEl("circle", { cx: lx, cy: ly, r: 4, fill: sl.color }));
        const shortName = sl.label.length > 13 ? sl.label.slice(0, 12) + "…" : sl.label;
        svg.appendChild(svgEl("text", { x: lx + 7, y: ly + 3.5, "font-size": 9.5, fill: "#334155" }, shortName));
        lx += shortName.length * 5.2 + 22;
      });
      pieBox.appendChild(svg);
    }

    // 3. Smart Narrative Box (Power BI style)
    const topState = stateList[0];
    const secondState = stateList[1];
    const thirdState = stateList[2];
    const febSum = rows.filter((r) => r.month_name === "February").reduce((s, r) => s + r.actual, 0);
    const janSum = rows.filter((r) => r.month_name === "January").reduce((s, r) => s + r.actual, 0);
    const posCnt = rows.filter((r) => r.actual > 0).length;
    const zeroCnt = rows.length - posCnt;
    const topShare = totalA > 0 && topState ? (topState.sumA / totalA) * 100 : 0;

    document.getElementById("p1Narrative").innerHTML = topState
      ? `
        <p><strong><u>${topState.name}</u></strong> had the highest total Sum of Actual Rainfall at <strong><u>${fmt(topState.sumA, 2)} mm</u></strong>${
          secondState ? `, followed by <strong><u>${secondState.name}</u></strong>` : ""
        }${thirdState ? ` and <strong><u>${thirdState.name}</u></strong>` : ""}.</p>
        <p><strong><u>February</u></strong> recorded <strong><u>${fmt(febSum, 2)} mm</u></strong> compared to <strong><u>${fmt(janSum, 2)} mm</u></strong> in <strong><u>January</u></strong>.</p>
        <p><strong><u>${topState.name}</u></strong> accounted for <strong><u>${fmt(topShare, 2)}%</u></strong> of total actual rainfall in the current selection.</p>
        <p>Across <strong><u>${rows.length.toLocaleString()}</u></strong> observations, <strong><u>${posCnt.toLocaleString()}</u></strong> recorded positive rainfall while <strong><u>${zeroCnt.toLocaleString()}</u></strong> were zero-rainfall days.</p>
      `
      : "<p>No records match the current filter.</p>";

    // 4. Clustered Column Chart (Top 10 states: January vs February vs Normal)
    const colBox = document.getElementById("p1ClusteredChart");
    colBox.innerHTML = "";
    const topCols = stateList.slice(0, 12);
    if (!topCols.length) {
      colBox.innerHTML = "<p style='color:#64748b;padding:24px;'>No data for selected filters.</p>";
      return;
    }

    const W = 1260, H = 265, m = { t: 18, r: 20, b: 64, l: 54 };
    const pw = W - m.l - m.r, ph = H - m.t - m.b;
    const maxV = Math.max(5, ...topCols.map((s) => Math.max(s.janA, s.febA, s.sumA))) * 1.12;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;height:auto;display:block" });

    for (let k = 0; k <= 3; k++) {
      const val = (maxV * k) / 3;
      const y = m.t + ph - (val / maxV) * ph;
      svg.appendChild(svgEl("line", { x1: m.l, y1: y, x2: W - m.r, y2: y, stroke: "#cbd5e1", "stroke-dasharray": k ? "2,2" : "" }));
      svg.appendChild(svgEl("text", { x: m.l - 8, y: y + 4, "text-anchor": "end", "font-size": 10.5, fill: "#475569" }, `${fmt(val, 0)} mm`));
    }

    const slot = pw / topCols.length;
    const bw = Math.min(22, slot * 0.24);
    topCols.forEach((s, i) => {
      const cx = m.l + i * slot + slot / 2;
      const bars = [
        { label: "Total Actual", val: s.sumA, color: "#118dff", offset: -bw * 1.1 },
        { label: "January", val: s.janA, color: "#00b8aa", offset: 0 },
        { label: "February", val: s.febA, color: "#6b007b", offset: bw * 1.1 },
      ];
      bars.forEach((b) => {
        const bh = (b.val / maxV) * ph;
        const rect = svgEl("rect", {
          x: cx + b.offset - bw / 2,
          y: m.t + ph - bh,
          width: bw,
          height: Math.max(1.5, bh),
          fill: b.color,
          style: "cursor:pointer",
        });
        rect.addEventListener("mousemove", (e) => {
          showTip(e, `<strong>${s.name}</strong><br>${b.label}: ${fmt(b.val, 2)} mm`);
        });
        rect.addEventListener("mouseleave", hideTip);
        svg.appendChild(rect);
      });
      const short = s.name.length > 14 ? s.name.slice(0, 13) + "…" : s.name;
      svg.appendChild(svgEl("text", { x: cx, y: H - 36, transform: `rotate(-20 ${cx} ${H - 36})`, "text-anchor": "end", "font-size": 10.5, fill: "#334155" }, short));
    });

    // Bottom-left legend
    [
      { label: "Total Actual", color: "#118dff", x: m.l },
      { label: "January", color: "#00b8aa", x: m.l + 95 },
      { label: "February", color: "#6b007b", x: m.l + 175 },
    ].forEach((lg) => {
      svg.appendChild(svgEl("circle", { cx: lg.x, cy: H - 10, r: 4.5, fill: lg.color }));
      svg.appendChild(svgEl("text", { x: lg.x + 8, y: H - 6, "font-size": 10.5, fill: "#334155" }, lg.label));
    });

    colBox.appendChild(svg);
  }

  // ==================== PAGE 2 ====================
  function renderPage2(rows) {
    const totalA = rows.reduce((s, r) => s + r.actual, 0);
    const janA = rows.filter((r) => r.month_name === "January").reduce((s, r) => s + r.actual, 0);
    const febA = rows.filter((r) => r.month_name === "February").reduce((s, r) => s + r.actual, 0);

    // 1. Donut chart (like friend's Page 2)
    const donutBox = document.getElementById("p2DonutChart");
    donutBox.innerHTML = "";
    const W = 360, H = 220, cx = 180, cy = 96, R = 74, r = 46;
    const svgD = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;height:auto;display:block" });

    if (totalA > 0) {
      const slices = [
        { label: "February", val: febA, color: "#118dff" },
        { label: "January", val: janA, color: "#12239e" },
      ];
      let start = -Math.PI / 2;
      slices.forEach((s) => {
        const frac = s.val / totalA;
        if (frac > 0) {
          const a = frac * Math.PI * 2;
          const end = start + a;
          const large = a > Math.PI ? 1 : 0;
          const x1 = cx + R * Math.cos(start), y1 = cy + R * Math.sin(start);
          const x2 = cx + R * Math.cos(end), y2 = cy + R * Math.sin(end);
          const x3 = cx + r * Math.cos(end), y3 = cy + r * Math.sin(end);
          const x4 = cx + r * Math.cos(start), y4 = cy + r * Math.sin(start);
          const d = frac >= 0.999
            ? `M ${cx} ${cy - R} A ${R} ${R} 0 1 1 ${cx - 0.01} ${cy - R} L ${cx - 0.01} ${cy - r} A ${r} ${r} 0 1 0 ${cx} ${cy - r} Z`
            : `M ${x1} ${y1} A ${R} ${R} 0 ${large} 1 ${x2} ${y2} L ${x3} ${y3} A ${r} ${r} 0 ${large} 0 ${x4} ${y4} Z`;
          const path = svgEl("path", { d, fill: s.color, stroke: "#fff", "stroke-width": 2 });
          path.addEventListener("mousemove", (e) => showTip(e, `<strong>${s.label}</strong><br>${fmt(s.val, 2)} mm (${fmt(frac * 100, 2)}%)`));
          path.addEventListener("mouseleave", hideTip);
          svgD.appendChild(path);

          const mid = start + a / 2;
          svgD.appendChild(svgEl("text", { x: cx + (R + 20) * Math.cos(mid), y: cy + (R + 14) * Math.sin(mid), "text-anchor": "middle", "font-size": 10.5, fill: "#334155" }, `${fmt(frac * 100, 1)}%`));
          start = end;
        }
      });
    }
    svgD.appendChild(svgEl("text", { x: cx, y: cy - 2, "text-anchor": "middle", "font-size": 16, "font-weight": "700", fill: "#0f172a" }, `${fmt(totalA, 1)} mm`));
    svgD.appendChild(svgEl("text", { x: cx, y: cy + 14, "text-anchor": "middle", "font-size": 10, fill: "#64748b" }, "Sum of Actual"));

    svgD.appendChild(svgEl("circle", { cx: 105, cy: 202, r: 4.5, fill: "#118dff" }));
    svgD.appendChild(svgEl("text", { x: 114, y: 206, "font-size": 10.5, fill: "#334155" }, "February"));
    svgD.appendChild(svgEl("circle", { cx: 195, cy: 202, r: 4.5, fill: "#12239e" }));
    svgD.appendChild(svgEl("text", { x: 204, y: 206, "font-size": 10.5, fill: "#334155" }, "January"));
    donutBox.appendChild(svgD);

    // 2. Bar Chart (Zero vs Positive Rainfall)
    const barBox = document.getElementById("p2BarChart");
    barBox.innerHTML = "";
    const zeroCnt = rows.filter((r) => r.actual === 0).length;
    const posCnt = rows.length - zeroCnt;
    const cats = [
      { label: "Zero Rainfall", val: zeroCnt, color: "#94a3b8" },
      { label: "Positive Rainfall", val: posCnt, color: "#118dff" },
      { label: "Deficit (< -19%)", val: rows.filter((r) => r.rainfall_category === "Deficit").length, color: "#d64550" },
      { label: "Excess (> +19%)", val: rows.filter((r) => r.rainfall_category === "Excess").length, color: "#00b8aa" },
    ];
    const maxC = Math.max(1, ...cats.map((c) => c.val));
    const Wb = 360, Hb = 185, mb = { t: 10, r: 44, b: 14, l: 105 };
    const svgB = svgEl("svg", { viewBox: `0 0 ${Wb} ${Hb}`, style: "width:100%;height:auto;display:block" });
    cats.forEach((c, i) => {
      const y = mb.t + i * 40;
      const w = (c.val / maxC) * (Wb - mb.l - mb.r);
      svgB.appendChild(svgEl("text", { x: mb.l - 8, y: y + 18, "text-anchor": "end", "font-size": 11, fill: "#334155" }, c.label));
      svgB.appendChild(svgEl("rect", { x: mb.l, y: y + 4, width: Math.max(2, w), height: 22, fill: c.color, rx: 2 }));
      svgB.appendChild(svgEl("text", { x: mb.l + w + 6, y: y + 19, "font-size": 10.5, "font-weight": "600", fill: "#0f172a" }, c.val.toLocaleString()));
    });
    barBox.appendChild(svgB);

    // 3. Treemap (Top 14 positive-rainfall states, clean Power BI grid layout)
    const tmBox = document.getElementById("p2Treemap");
    tmBox.innerHTML = "";
    const posStates = summarizeByState(rows).filter((s) => s.sumA > 0).slice(0, 14);
    if (!posStates.length) {
      tmBox.innerHTML = "<p style='color:#64748b;padding:30px;'>No positive rainfall states in selection.</p>";
      return;
    }

    const Wt = 760, Ht = 445;
    const svgT = svgEl("svg", { viewBox: `0 0 ${Wt} ${Ht}`, style: "width:100%;height:auto;display:block" });

    // Simple recursive slice-and-dice treemap layout
    function layoutTreemap(items, x, y, w, h, vertical) {
      if (!items.length) return;
      if (items.length === 1) {
        drawTile(items[0], x, y, w, h);
        return;
      }
      const total = items.reduce((s, d) => s + d.sumA, 0);
      let half = 0, splitIdx = 1;
      for (let i = 0; i < items.length - 1; i++) {
        half += items[i].sumA;
        splitIdx = i + 1;
        if (half >= total * 0.45) break;
      }
      const frac = total > 0 ? half / total : 0.5;
      const leftItems = items.slice(0, splitIdx);
      const rightItems = items.slice(splitIdx);
      if (vertical) {
        const w1 = w * frac;
        layoutTreemap(leftItems, x, y, w1, h, !vertical);
        layoutTreemap(rightItems, x + w1, y, w - w1, h, !vertical);
      } else {
        const h1 = h * frac;
        layoutTreemap(leftItems, x, y, w, h1, !vertical);
        layoutTreemap(rightItems, x, y + h1, w, h - h1, !vertical);
      }
    }

    let tileIdx = 0;
    function drawTile(item, x, y, w, h) {
      const color = PBI_PALETTE[tileIdx % PBI_PALETTE.length];
      tileIdx++;
      const rect = svgEl("rect", {
        x: x + 1,
        y: y + 1,
        width: Math.max(1, w - 2),
        height: Math.max(1, h - 2),
        fill: color,
        stroke: filters.state === item.name ? "#0f172a" : "#ffffff",
        "stroke-width": filters.state === item.name ? 3 : 1.5,
        style: "cursor:pointer",
      });
      rect.addEventListener("mousemove", (e) => {
        showTip(e, `<strong>${item.name}</strong><br>Total Actual: ${fmt(item.sumA, 2)} mm<br>Click to filter`);
      });
      rect.addEventListener("mouseleave", hideTip);
      rect.addEventListener("click", () => {
        filters.state = filters.state === item.name ? "ALL" : item.name;
        document.getElementById("fState").value = filters.state;
        renderAll();
      });
      svgT.appendChild(rect);

      if (w > 64 && h > 36) {
        svgT.appendChild(svgEl("text", { x: x + 7, y: y + 17, "font-size": 11, "font-weight": "700", fill: "#ffffff", "pointer-events": "none" }, item.name));
        svgT.appendChild(svgEl("text", { x: x + 7, y: y + h - 8, "font-size": 10.5, fill: "#ffffff", "pointer-events": "none" }, `${fmt(item.sumA, 2)} mm`));
      }
    }

    layoutTreemap(posStates, 0, 0, Wt, Ht, true);
    tmBox.appendChild(svgT);
  }

  // ==================== PAGE 3 ====================
  function renderSparkKpi(containerId, values, mainVal, goalText, isGood) {
    const box = document.getElementById(containerId);
    box.innerHTML = "";
    const W = 380, H = 150;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;height:auto;display:block" });
    const maxV = Math.max(0.01, ...values) * 1.15;
    const pts = values.map((v, i) => {
      const x = (i / Math.max(1, values.length - 1)) * W;
      const y = H - 8 - (v / maxV) * (H - 20);
      return `${x},${y}`;
    });
    const poly = `0,${H} ${pts.join(" ")} ${W},${H}`;
    svg.appendChild(svgEl("polygon", { points: poly, fill: isGood ? "rgba(74, 222, 128, 0.55)" : "rgba(248, 113, 113, 0.55)" }));
    box.appendChild(svg);

    const overlay = document.createElement("div");
    overlay.className = "kpi-metric-float";
    overlay.innerHTML = `
      <div class="kpi-big" style="color:${isGood ? "#16a34a" : "#dc2626"};">${mainVal} ${isGood ? "✓" : "!"}</div>
      <div class="kpi-goal">${goalText}</div>
    `;
    box.appendChild(overlay);
  }

  function renderPage3() {
    const rows = getFiltered();
    const sumA = rows.reduce((s, r) => s + r.actual, 0);
    const sumN = rows.reduce((s, r) => s + r.normal, 0);
    const pctVsNormal = sumN > 0 ? ((sumA - sumN) / sumN) * 100 : 0;

    const stateVals = summarizeByState(rows).slice(0, 16).map((s) => s.sumA);
    const dailyObs = REG.filter((d) => !d.is_forecast).map((d) => d.avg_actual);
    const janSum = rows.filter((r) => r.month_name === "January").reduce((s, r) => s + r.actual, 0);
    const febSum = rows.filter((r) => r.month_name === "February").reduce((s, r) => s + r.actual, 0);
    const febVsJan = janSum > 0 ? ((febSum - janSum) / janSum) * 100 : 0;

    renderSparkKpi(
      "kpiSpark1",
      stateVals.length ? stateVals : [0, 0],
      `${fmt(sumA, 2)} mm`,
      `Goal: ${fmt(sumN, 2)} mm (${fmtSigned(pctVsNormal, 2)}%)`,
      pctVsNormal >= -19
    );

    const avgA = rows.length ? sumA / rows.length : 0;
    const avgN = rows.length ? sumN / rows.length : 0;
    renderSparkKpi(
      "kpiSpark2",
      dailyObs,
      `${fmt(avgA, 2)} mm`,
      `Goal: ${fmt(avgN, 2)} mm (${fmtSigned(pctVsNormal, 2)}%)`,
      avgA >= avgN
    );

    renderSparkKpi(
      "kpiSpark3",
      [janSum, febSum],
      `${fmt(febSum, 2)} mm`,
      `Goal (Jan): ${fmt(janSum, 2)} mm (${fmtSigned(febVsJan, 1)}%)`,
      febSum >= janSum
    );

    // Regression chart
    const regBox = document.getElementById("p3RegressionChart");
    regBox.innerHTML = "";
    const rm = METRICS.regression;
    document.getElementById("regSub").textContent =
      `MAE: ${fmt(rm.mae, 4)} mm | RMSE: ${fmt(rm.rmse, 4)} mm | R²: ${fmt(rm.r2, 4)} (Forecast = Estimate Only)`;

    const W = 720, H = 225, m = { t: 16, r: 20, b: 32, l: 44 };
    const pw = W - m.l - m.r, ph = H - m.t - m.b;
    const maxY = Math.max(0.8, ...REG.map((d) => Math.max(d.avg_actual || 0, d.predicted_avg_actual || 0))) * 1.12;
    const xPos = (i) => m.l + (i / (REG.length - 1)) * pw;
    const yPos = (v) => m.t + ph - (v / maxY) * ph;
    const svgR = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, style: "width:100%;height:auto;display:block" });

    for (let k = 0; k <= 3; k++) {
      const val = (maxY * k) / 3;
      const y = yPos(val);
      svgR.appendChild(svgEl("line", { x1: m.l, y1: y, x2: W - m.r, y2: y, stroke: "#e2e8f0" }));
      svgR.appendChild(svgEl("text", { x: m.l - 6, y: y + 4, "text-anchor": "end", "font-size": 9.5, fill: "#64748b" }, fmt(val, 2)));
    }
    const obs = REG.map((d, i) => ({ ...d, i })).filter((d) => !d.is_forecast);
    const fc = REG.map((d, i) => ({ ...d, i })).filter((d) => d.is_forecast);
    svgR.appendChild(svgEl("polyline", { points: obs.map((d) => `${xPos(d.i)},${yPos(d.avg_actual)}`).join(" "), fill: "none", stroke: "#118dff", "stroke-width": 1.8 }));
    svgR.appendChild(svgEl("polyline", { points: obs.map((d) => `${xPos(d.i)},${yPos(d.predicted_avg_actual)}`).join(" "), fill: "none", stroke: "#0f172a", "stroke-width": 2 }));
    if (fc.length && obs.length) {
      const bridge = [obs[obs.length - 1], ...fc];
      svgR.appendChild(svgEl("polyline", { points: bridge.map((d) => `${xPos(d.i)},${yPos(d.predicted_avg_actual)}`).join(" "), fill: "none", stroke: "#0284c7", "stroke-width": 2, "stroke-dasharray": "5,3" }));
    }
    REG.forEach((d, i) => {
      if (i % 12 === 0 || i === REG.length - 1) {
        svgR.appendChild(svgEl("text", { x: xPos(i), y: H - 8, "text-anchor": "middle", "font-size": 9.5, fill: "#64748b" }, d.date.slice(5)));
      }
    });
    regBox.appendChild(svgR);

    // What-If simulator
    document.getElementById("whatIfLabel").textContent = `${whatIfPct >= 0 ? "+" : ""}${whatIfPct}%`;
    const factor = 1 + whatIfPct / 100;
    const adjA = sumA * factor;
    document.getElementById("wiOrig").textContent = `${fmt(sumA, 2)} mm`;
    document.getElementById("wiAdj").textContent = `${fmt(adjA, 2)} mm`;
    document.getElementById("wiDiff").textContent = `${fmtSigned(adjA - sumA, 2)} mm`;

    const wiBox = document.getElementById("p3WhatIfChart");
    wiBox.innerHTML = "";
    const top5 = summarizeByState(rows).slice(0, 5);
    const Ww = 480, Hw = 138, mw = { t: 10, r: 16, b: 26, l: 42 };
    const pww = Ww - mw.l - mw.r, phw = Hw - mw.t - mw.b;
    const maxW = Math.max(5, ...top5.map((s) => Math.max(s.sumA, s.sumA * factor))) * 1.15;
    const svgW = svgEl("svg", { viewBox: `0 0 ${Ww} ${Hw}`, style: "width:100%;height:auto;display:block" });
    const slotW = pww / Math.max(1, top5.length);
    top5.forEach((s, i) => {
      const cx = mw.l + i * slotW + slotW / 2;
      const h1 = (s.sumA / maxW) * phw;
      const h2 = ((s.sumA * factor) / maxW) * phw;
      svgW.appendChild(svgEl("rect", { x: cx - 15, y: mw.t + phw - h1, width: 13, height: Math.max(1.5, h1), fill: "#94a3b8" }));
      svgW.appendChild(svgEl("rect", { x: cx + 2, y: mw.t + phw - h2, width: 13, height: Math.max(1.5, h2), fill: "#118dff" }));
      svgW.appendChild(svgEl("text", { x: cx, y: Hw - 8, "text-anchor": "middle", "font-size": 9, fill: "#334155" }, s.name.slice(0, 10)));
    });
    wiBox.appendChild(svgW);
  }

  init();
})();
