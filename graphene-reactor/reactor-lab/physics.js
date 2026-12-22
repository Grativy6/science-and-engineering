/* All model quantities are dimensionless unless a unit is shown. */
const Physics = (() => {
  const sectors = 'ABCDEFGHIJKL';

  function drum({advance, width, halfLife, pulse}) {
    const heat = Array(12).fill(0);
    const dose = Array(12).fill(0);
    const history = [];
    const decay = Math.pow(.5, 1 / halfLife);
    for (let tick = 0; tick < pulse; tick++) {
      const offset = tick * advance;
      const hits = [];
      for (let i = 0; i < 12; i++) {
        // Intersect a 30° copper sector with a beam centered at 12 o'clock.
        const center = ((3600 + i * 30 - offset + 180) % 360) - 180;
        let overlap = 0;
        for (const x of [center - 360, center, center + 360]) {
          overlap += Math.max(0, Math.min(x + 15, width / 2) - Math.max(x - 15, -width / 2));
        }
        const hit = overlap / width;
        hits.push(hit);
        dose[i] += hit;
        heat[i] = heat[i] * decay + hit;
      }
      history.push({hits, heat:heat.slice(), offset});
    }
    const spread = Math.max(...dose) - Math.min(...dose);
    return {history, dose, heat, reached:dose.filter(x=>x>1e-9).length,
            peak:Math.max(...heat), spread, offset:history.at(-1).offset};
  }

  return {drum,sectors};
})();
