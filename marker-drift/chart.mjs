// SPDX-License-Identifier: Apache-2.0
// This drawing is a view of saved decisions. One cell equals one new loop.
export function render(decisions) {
  const ink = '#172f36',
    sky = '#d8edeb',
    warm = '#ffe5d3',
    red = '#a33b20',
    teal = '#08675e';
  const items = [];
  const label = (x, y, s, size = 17, color = ink, weight = 500, anchor = 'start') =>
    items.push(
      '<text x="' +
        x +
        '" y="' +
        y +
        '" fill="' +
        color +
        '" font-size="' +
        size +
        '" font-weight="' +
        weight +
        '" text-anchor="' +
        anchor +
        '">' +
        s +
        '</text>',
    );
  const path = (d, color, width = 2.2) =>
    items.push(
      '<path d="' +
        d +
        '" stroke="' +
        color +
        '" stroke-width="' +
        width +
        '" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    );
  const cell = (x, y, w, h, fill, r = 5) =>
    items.push(
      '<rect x="' +
        x +
        '" y="' +
        y +
        '" width="' +
        w +
        '" height="' +
        h +
        '" rx="' +
        r +
        '" fill="' +
        fill +
        '"/>',
    );
  cell(0, 0, 1040, 542, '#f9f8f2', 14);
  label(28, 40, 'MARKER DRIFT     /     LANTERN SCARF', 15, teal, 700);
  label(28, 83, 'Sixteen stitches in. Sixteen loops out.', 33, ink, 700);
  label(
    28,
    113,
    'Read left to right in working order. The orange line separates the two panels.',
    18,
  );
  ['ROW', 'NEW LOOPS', 'OLD', 'NEW'].forEach((s, i) =>
    label([28, 243, 846, 941][i], 162, s, 14, teal, 700),
  );
  decisions.slice(0, 5).forEach(({ check, name }, i) => {
    const y = 201 + i * 61,
      ok = check.decision === 'MATCH';
    label(28, y + 1, name, 18, ink, 600);
    label(28, y + 20, check.decision, 12, ok ? teal : red, 700);
    let n = 0;
    for (const op of check.row.split(' ')) {
      const x = 243 + n * 36;
      if (op === '|') {
        path('M' + (x - 3) + ' ' + (y - 22) + 'v50', red, 3);
        continue;
      }
      cell(x, y - 15, 30, 38, op === 'YO' ? warm : sky);
      const cx = x + 15;
      if (op === 'YO')
        items.push(
          '<circle cx="' +
            cx +
            '" cy="' +
            (y + 4) +
            '" r="7" fill="none" stroke="' +
            red +
            '" stroke-width="2.6"/>',
        );
      if (op === 'K') path('M' + cx + ' ' + (y - 5) + 'v18', teal, 2);
      if (op === 'SSK' || op === 'K2TOG') {
        const side = op === 'SSK' ? -7 : 7;
        path('M' + (cx - side) + ' ' + (y + 13) + 'L' + (cx + side) + ' ' + (y - 5), ink, 3.6);
      }
      n++;
    }
    [check.consumed, check.made].forEach((a, j) =>
      label(846 + j * 95, y + 10, a.join(' / '), 19, a[0] === 8 ? ink : red, 700),
    );
  });
  path('M28 491H1012', '#b2c9c5', 1);
  label(
    28,
    521,
    'Vertical = knit      Circle = yarn over      Diagonal = decrease lean      OLD / NEW counts are shown per panel.',
    16,
  );
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 542" width="1040" height="542" role="img" aria-labelledby="title desc">\n<title id="title">Same total, different mistakes</title><desc id="desc">Five sixteen-loop rows expose a moved marker, a loop crossing the marker, an offset eyelet and a wrong decrease direction.</desc>\n<g font-family="Arial, sans-serif">\n' +
    items.join('\n') +
    '\n</g></svg>\n'
  );
}
