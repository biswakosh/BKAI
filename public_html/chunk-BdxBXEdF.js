// Lightweight browser-native SVG chart engine implementing the zardEcharts API
function esc(s) {
  return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function numVal(v) {
  if (v == null) return 0;
  if (typeof v === 'number') return Number.isFinite(v) ? v : 0;
  if (typeof v === 'object' && 'value' in v) return numVal(v.value);
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
}

function buildSmoothPath(pts) {
  if (!pts.length) return '';
  if (pts.length === 1) return `M${pts[0].x.toFixed(1)},${pts[0].y.toFixed(1)}`;
  let d = `M${pts[0].x.toFixed(1)},${pts[0].y.toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i === 0 ? i : i - 1];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[i + 2 < pts.length ? i + 2 : i + 1];
    const cp1x = p1.x + (p2.x - p0.x) / 6;
    const cp1y = p1.y + (p2.y - p0.y) / 6;
    const cp2x = p2.x - (p3.x - p1.x) / 6;
    const cp2y = p2.y - (p3.y - p1.y) / 6;
    d += ` C${cp1x.toFixed(1)},${cp1y.toFixed(1)} ${cp2x.toFixed(1)},${cp2y.toFixed(1)} ${p2.x.toFixed(1)},${p2.y.toFixed(1)}`;
  }
  return d;
}

function arcPath(cx, cy, rOut, rIn, startA, endA) {
  const large = endA - startA > Math.PI ? 1 : 0;
  const x1 = cx + rOut * Math.cos(startA);
  const y1 = cy + rOut * Math.sin(startA);
  const x2 = cx + rOut * Math.cos(endA);
  const y2 = cy + rOut * Math.sin(endA);
  if (rIn <= 0.5) {
    return `M${cx.toFixed(2)},${cy.toFixed(2)} L${x1.toFixed(2)},${y1.toFixed(2)} A${rOut},${rOut} 0 ${large} 1 ${x2.toFixed(2)},${y2.toFixed(2)} Z`;
  }
  const x3 = cx + rIn * Math.cos(endA);
  const y3 = cy + rIn * Math.sin(endA);
  const x4 = cx + rIn * Math.cos(startA);
  const y4 = cy + rIn * Math.sin(startA);
  return `M${x1.toFixed(2)},${y1.toFixed(2)} A${rOut},${rOut} 0 ${large} 1 ${x2.toFixed(2)},${y2.toFixed(2)} L${x3.toFixed(2)},${y3.toFixed(2)} A${rIn},${rIn} 0 ${large} 0 ${x4.toFixed(2)},${y4.toFixed(2)} Z`;
}

function renderSVG(opt, width, height) {
  const W = Math.max(120, Math.round(width || 600));
  const H = Math.max(100, Math.round(height || 260));
  const palette = Array.isArray(opt?.color) && opt.color.length ? opt.color : ['#5B5BF7', '#00F5D4', '#8B5CF6', '#EC4899', '#F59E0B'];
  const series = Array.isArray(opt?.series) ? opt.series : [];
  const uid = 'zc' + Math.random().toString(36).slice(2, 8);

  if (!series.length) {
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"></svg>`;
  }

  // Pie / Donut
  if (series[0].type === 'pie') {
    const s = series[0];
    const items = Array.isArray(s.data) ? s.data : [];
    const total = items.reduce((acc, it) => acc + Math.max(0, numVal(it)), 0) || 1;
    const cx = W / 2;
    const cy = H / 2;
    const maxR = Math.min(W, H) / 2 - 6;
    const parseR = (val, def) => {
      if (typeof val === 'number') return Math.min(maxR, val);
      if (typeof val === 'string' && val.endsWith('%')) return (parseFloat(val) / 100) * maxR;
      return def;
    };
    const rArr = Array.isArray(s.radius) ? s.radius : [0, s.radius ?? '75%'];
    const rIn = parseR(rArr[0], 0);
    const rOut = parseR(rArr[1], maxR);
    const padAngle = ((s.padAngle || 0) * Math.PI) / 180;
    let angle = -Math.PI / 2;
    const paths = items.map((it, idx) => {
      const val = Math.max(0, numVal(it));
      const slice = (val / total) * (Math.PI * 2);
      const a0 = angle + padAngle / 2;
      const a1 = Math.max(a0 + 0.01, angle + slice - padAngle / 2);
      angle += slice;
      const fill = it?.itemStyle?.color || it?.fill || palette[idx % palette.length];
      return `<path data-series="0" data-index="${idx}" d="${arcPath(cx, cy, rOut, rIn, a0, a1)}" fill="${esc(fill)}" style="transition:opacity .15s;cursor:pointer;" />`;
    }).join('');
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%">${paths}</svg>`;
  }

  // Cartesian (line / area / bar)
  const xAx = Array.isArray(opt.xAxis) ? opt.xAxis[0] : (opt.xAxis || {});
  const yAx = Array.isArray(opt.yAxis) ? opt.yAxis[0] : (opt.yAxis || {});
  const labels = Array.isArray(xAx.data) ? xAx.data : (series[0]?.data || []).map((_, i) => String(i + 1));
  const yShow = yAx.show !== false;
  const padL = yShow ? 44 : 12;
  const padR = 14;
  const padT = 14;
  const padB = xAx.show === false ? 10 : 28;
  const plotW = Math.max(40, W - padL - padR);
  const plotH = Math.max(40, H - padT - padB);

  let maxV = typeof yAx.max === 'number' ? yAx.max : 0;
  const isStacked = series.some(s => Boolean(s.stack));
  if (!maxV) {
    if (isStacked) {
      for (let i = 0; i < labels.length; i++) {
        const sum = series.reduce((a, s) => a + Math.max(0, numVal(s.data?.[i])), 0);
        if (sum > maxV) maxV = sum;
      }
    } else {
      for (const s of series) {
        for (const d of (s.data || [])) {
          const v = numVal(d);
          if (v > maxV) maxV = v;
        }
      }
    }
    maxV = maxV > 0 ? maxV * 1.12 : 100;
  }
  const minV = typeof yAx.min === 'number' ? yAx.min : 0;
  const spanV = Math.max(1, maxV - minV);
  const mutedColor = yAx?.axisLabel?.color || xAx?.axisLabel?.color || 'rgba(148, 163, 184, 0.75)';
  const gridColor = 'rgba(148, 163, 184, 0.14)';

  let defs = '';
  let gridSvg = '';
  const ticks = 4;
  for (let i = 0; i <= ticks; i++) {
    const ratio = i / ticks;
    const y = padT + plotH - ratio * plotH;
    const val = minV + ratio * spanV;
    gridSvg += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${padL + plotW}" y2="${y.toFixed(1)}" stroke="${gridColor}" stroke-dasharray="3 4" />`;
    if (yShow) {
      let lbl = String(Math.round(val));
      if (typeof yAx?.axisLabel?.formatter === 'function') {
        try { lbl = String(yAx.axisLabel.formatter(val)); } catch {}
      } else if (val >= 1000) {
        lbl = `${(val / 1000).toFixed(val % 1000 === 0 ? 0 : 1)}k`;
      }
      gridSvg += `<text x="${padL - 8}" y="${(y + 3.5).toFixed(1)}" text-anchor="end" fill="${esc(mutedColor)}" font-size="11" font-family="inherit">${esc(lbl)}</text>`;
    }
  }

  // X Axis labels (spaced nicely)
  let xLabelsSvg = '';
  if (xAx.show !== false && labels.length > 0) {
    const step = Math.max(1, Math.ceil(labels.length / Math.max(2, Math.floor(plotW / 64))));
    for (let i = 0; i < labels.length; i += step) {
      const x = labels.length === 1 ? padL + plotW / 2 : padL + (i / (labels.length - 1)) * plotW;
      let txt = String(labels[i] ?? '');
      if (typeof xAx?.axisLabel?.formatter === 'function') {
        try { txt = String(xAx.axisLabel.formatter(txt, i)); } catch {}
      }
      xLabelsSvg += `<text x="${x.toFixed(1)}" y="${(H - 6).toFixed(1)}" text-anchor="middle" fill="${esc(mutedColor)}" font-size="11" font-family="inherit">${esc(txt)}</text>`;
    }
  }

  // Series rendering
  let bodySvg = '';
  const barSeries = series.filter(s => s.type === 'bar');
  if (barSeries.length > 0) {
    const count = Math.max(1, labels.length);
    const groupW = plotW / count;
    const barW = Math.max(3, Math.min(28, (groupW * 0.68) / (isStacked ? 1 : barSeries.length)));
    const stackTotals = new Array(count).fill(0);
    barSeries.forEach((s, si) => {
      const col = s?.itemStyle?.color || palette[si % palette.length];
      for (let i = 0; i < count; i++) {
        const val = Math.max(0, numVal(s.data?.[i]));
        const h = (val / spanV) * plotH;
        const baseH = isStacked ? (stackTotals[i] / spanV) * plotH : 0;
        if (isStacked) stackTotals[i] += val;
        const x = isStacked
          ? padL + i * groupW + (groupW - barW) / 2
          : padL + i * groupW + (groupW - barW * barSeries.length) / 2 + si * barW;
        const y = padT + plotH - baseH - h;
        const itemCol = s.data?.[i]?.itemStyle?.color || col;
        bodySvg += `<rect data-series="${si}" data-index="${i}" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${Math.max(1, h).toFixed(1)}" rx="3" fill="${esc(itemCol)}" />`;
      }
    });
  }

  series.forEach((s, si) => {
    if (s.type === 'bar' || s.type === 'pie') return;
    const col = s?.lineStyle?.color || s?.itemStyle?.color || palette[si % palette.length];
    const pts = (s.data || []).map((d, i) => {
      const v = numVal(d);
      const x = labels.length <= 1 ? padL + plotW / 2 : padL + (i / (labels.length - 1)) * plotW;
      const y = padT + plotH - ((v - minV) / spanV) * plotH;
      return { x, y, v };
    });
    if (!pts.length) return;
    const dLine = s.smooth !== false ? buildSmoothPath(pts) : pts.map((p, i) => `${i === 0 ? 'M' : 'L'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
    if (s.areaStyle) {
      const gid = `${uid}_g${si}`;
      defs += `<linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${esc(col)}" stop-opacity="0.38"/><stop offset="100%" stop-color="${esc(col)}" stop-opacity="0.02"/></linearGradient>`;
      const areaD = `${dLine} L${pts[pts.length - 1].x.toFixed(1)},${(padT + plotH).toFixed(1)} L${pts[0].x.toFixed(1)},${(padT + plotH).toFixed(1)} Z`;
      bodySvg += `<path d="${areaD}" fill="url(#${gid})" />`;
    }
    const sw = s?.lineStyle?.width || 2.2;
    bodySvg += `<path d="${dLine}" fill="none" stroke="${esc(col)}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" />`;
    bodySvg += pts.map((p, i) => `<circle data-series="${si}" data-index="${i}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.5" fill="${esc(col)}" fill-opacity="0" style="cursor:pointer" />`).join('');
  });

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" height="100%"><defs>${defs}</defs>${gridSvg}${xLabelsSvg}${bodySvg}</svg>`;
}

export const zardEcharts = {
  init(dom, _theme, initOpts) {
    let disposed = false;
    let currentOpt = null;
    const listeners = new Map();
    let tipEl = null;

    const getSize = () => {
      if (dom && typeof dom.getBoundingClientRect === 'function') {
        const rect = dom.getBoundingClientRect();
        return {
          w: rect.width > 20 ? rect.width : (dom.clientWidth || initOpts?.width || 600),
          h: rect.height > 20 ? rect.height : (dom.clientHeight || initOpts?.height || 260),
        };
      }
      return { w: initOpts?.width || 600, h: initOpts?.height || 260 };
    };

    const draw = () => {
      if (disposed || !dom || !currentOpt) return;
      const { w, h } = getSize();
      dom.style.position = dom.style.position || 'relative';
      const svgHtml = renderSVG(currentOpt, w, h);
      let wrap = dom.querySelector('[data-zc-wrap]');
      if (!wrap) {
        dom.innerHTML = '';
        wrap = document.createElement('div');
        wrap.setAttribute('data-zc-wrap', '1');
        wrap.style.cssText = 'width:100%;height:100%;position:relative;';
        dom.appendChild(wrap);
      }
      wrap.innerHTML = svgHtml;

      // Simple interactive tooltip on hover
      const series = Array.isArray(currentOpt.series) ? currentOpt.series : [];
      const xAx = Array.isArray(currentOpt.xAxis) ? currentOpt.xAxis[0] : (currentOpt.xAxis || {});
      const labels = Array.isArray(xAx.data) ? xAx.data : [];
      const nodes = wrap.querySelectorAll('[data-index]');
      nodes.forEach((node) => {
        node.addEventListener('mouseenter', (ev) => {
          const si = Number(node.getAttribute('data-series') || 0);
          const idx = Number(node.getAttribute('data-index') || 0);
          if (node.tagName === 'circle') node.setAttribute('fill-opacity', '1');
          if (!tipEl) {
            tipEl = document.createElement('div');
            tipEl.style.cssText = 'position:absolute;pointer-events:none;z-index:20;padding:6px 10px;border-radius:10px;font-size:12px;background:rgba(12,17,34,0.94);color:#e8eaf6;border:1px solid rgba(255,255,255,0.12);box-shadow:0 8px 24px rgba(0,0,0,0.35);white-space:nowrap;';
          }
          const s = series[si] || {};
          const item = s.data?.[idx];
          const title = (item && item.name) || labels[idx] || s.name || '';
          const val = numVal(item);
          tipEl.textContent = title ? `${title}: ${val.toLocaleString()}` : String(val);
          if (!tipEl.parentNode) wrap.appendChild(tipEl);
          const rect = wrap.getBoundingClientRect();
          const left = Math.min(Math.max(8, ev.clientX - rect.left + 10), Math.max(8, rect.width - 140));
          const top = Math.max(6, ev.clientY - rect.top - 32);
          tipEl.style.left = left + 'px';
          tipEl.style.top = top + 'px';
          tipEl.style.display = 'block';
        });
        node.addEventListener('mouseleave', () => {
          if (node.tagName === 'circle') node.setAttribute('fill-opacity', '0');
          if (tipEl) tipEl.style.display = 'none';
        });
      });
    };

    return {
      setOption(opt) {
        currentOpt = opt;
        draw();
      },
      resize() {
        draw();
      },
      dispose() {
        disposed = true;
        listeners.clear();
        if (dom) dom.innerHTML = '';
      },
      isDisposed() {
        return disposed;
      },
      showLoading() {},
      hideLoading() {},
      on(ev, fn) {
        if (!listeners.has(ev)) listeners.set(ev, new Set());
        listeners.get(ev).add(fn);
      },
      off(ev, fn) {
        listeners.get(ev)?.delete(fn);
      },
      dispatchAction() {},
      renderToSVGString() {
        return renderSVG(currentOpt || {}, initOpts?.width || 600, initOpts?.height || 260);
      },
    };
  },
};
