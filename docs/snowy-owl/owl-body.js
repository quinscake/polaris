// The owl's full body: natural plumage, or the white suit and bubble helmet. Polaris itself draws only owlHead() and
// cfOwl(), so this part lives here. To use it, paste it into the script in index.html after owlHead(): it needs owlHead,
// owlFill, lfC, lfDisc, lfOval, lfStar, lfStroke and lfTint from there.
function owlBodyBare(g) {
  var i, j, s, ink = '#121C51', blue = '#A4B5FC';
  g.save(); g.translate(0, -0.265); g.scale(0.00324, 0.00324);
  for (i = -1; i <= 1; i += 2) {
    g.save(); g.translate(i * 121, 608);
    owlFill(g, 'M-76 86 Q-78 38 -44 28 L-44 -52 H44 V28 Q77 36 78 87 Q10 91 -76 86Z', '#F4F6FF');
    owlFill(g, 'M-57 -50 Q-85 23 -43 20 Q-19 52 4 27 Q24 49 41 22 Q79 31 61 -46Z', '#D6DFFF');
    for (j = -1; j <= 1; j++) {
      g.save(); g.translate(j * 60, 78 - 7 * Math.abs(j)); g.rotate(-0.33 * j);
      owlFill(g, 'M-16 3 C-16 -22 19 -23 18 2 Q15 22 2 31 Q-4 33 -9 23Z', ink); g.restore();
    }
    g.restore();
  }
  owlFill(g, 'M-139 83 C-250 143 -270 365 -218 486 Q-178 607 0 605 Q178 607 218 486 C270 365 250 143 139 83Z', '#BBC7FF');
  owlFill(g, 'M-82 122 C-85 209 -167 283 -150 438 C-142 537 -62 589 0 590 C62 589 142 537 150 438 C167 283 85 209 82 122Z', '#FFFFFF');
  for (i = -1; i <= 1; i += 2) {
    g.save(); g.scale(i, 1);
    for (j = 0; j < 3; j++) {
      s = 1 - j * 0.168;
      g.save(); g.translate(59 - j * 7, 294 + j * 72); g.scale(s, s);
      owlFill(g, 'M-34 -6 Q-34 -14 -24 -14 L22 -14 C42 -14 31 10 5 11 Q-28 16 -34 -6Z', '#6576CE');
      g.restore();
    }
    // One tapered wing per side. Clip the curved bars to the folded feathers.
    g.beginPath(); g.moveTo(143, 125); g.bezierCurveTo(299, 179, 386, 388, 249, 568);
    g.quadraticCurveTo(237, 584, 224, 576); g.bezierCurveTo(103, 509, 138, 287, 143, 125);
    g.closePath(); g.fillStyle = '#F8FAFF'; g.fill(); g.clip();
    owlFill(g, 'M125 186 Q201 338 334 322 L334 385 Q213 405 125 186Z', blue);
    owlFill(g, 'M145 326 Q229 451 333 431 V608 H147Z', blue);
    owlFill(g, 'M145 326 Q229 451 333 431 V481 Q210 490 145 326Z', '#5362BC');
    owlFill(g, 'M164 430 Q232 543 323 517 V605 H164Z', '#4653AC');
    g.restore();
  }
  g.restore();
}
// A soft one-piece suit. The wings pivot at the shoulders and each boot swings from the hip.
function owlBoot(g, side, bend) {
  var i;
  g.save(); g.translate(0.26 * side, 1.39); g.scale(side, 1); g.rotate(-bend);
  lfStroke(g, 'M0 0 Q-0.02 0.21 0.07 0.36', '#6751CB', 0.192);
  lfStroke(g, 'M-0.038 0.09 Q-0.027 0.24 0.043 0.34', '#9485FF', 0.094);
  g.translate(0.07, 0.33); g.rotate(bend * 0.37);
  owlFill(g, 'M-0.175 0.09 Q-0.192 0.007 -0.104 -0.048 L0.116 -0.033 Q0.39 -0.053 0.362 0.139 Q0.351 0.212 0.209 0.214 H-0.073 Q-0.179 0.211 -0.175 0.09Z', '#172668');
  owlFill(g, 'M-0.179 0.08 Q-0.185 -0.038 -0.111 -0.066 L0.096 -0.069 Q0.169 -0.061 0.174 -0.022 Q0.368 -0.021 0.362 0.122 H-0.18Z', '#089DEA');
  owlFill(g, 'M-0.166 0.025 Q-0.145 -0.071 -0.087 -0.067 H0.089 Q0.168 -0.068 0.18 -0.019 Q0.271 -0.023 0.301 0.015Z', '#69E9FF');
  lfStroke(g, 'M-0.128 0.124 H0.325', '#B7F3FF', 0.019);
  for (i = 0; i < 4; i++) {
    g.fillStyle = '#606CD0'; g.fillRect(-0.072 + i * 0.109, 0.138, 0.022, 0.067);
  }
  g.restore();
}
function owlWing(g, side, lift) {
  g.save(); g.translate(0.52 * side, 0.82); g.scale(side, 1); g.rotate(-lift);
  owlFill(g, 'M-0.109 0.068 C-0.029 -0.173 0.229 -0.125 0.297 0.127 Q0.376 0.407 0.26 0.626 Q0.065 0.628 -0.075 0.445 Q-0.218 0.269 -0.109 0.068Z', '#AE99F8');
  owlFill(g, 'M-0.122 0.075 C-0.028 -0.177 0.229 -0.122 0.297 0.127 Q0.361 0.347 0.263 0.56 Q0.043 0.514 -0.048 0.367 Q-0.164 0.199 -0.122 0.075Z', '#FAFCFF');
  owlFill(g, 'M0.315 0.284 Q0.257 0.461 0.078 0.493 L0.166 0.565 Q0.31 0.53 0.32 0.408Z', '#D7D8FF');
  g.restore();
}
function owlBodySuit(g, o) {
  var float = o.float || 0, kick = o.kick || 0;
  // A short tail tucks behind the round belly.
  g.save(); g.translate(0.17, 1.22); g.rotate(-0.52 * float);
  owlFill(g, 'M0 0 Q0.41 -0.03 0.84 0.18 Q0.655 0.598 0 0.307Z', '#A69BF6');
  owlFill(g, 'M0 0 Q0.427 -0.045 0.92 0.052 Q0.757 0.358 0.116 0.224Z', '#E8E9FF');
  g.restore();
  owlBoot(g, -1, 0.11 + float * (0.69 + 0.23 * kick));
  owlBoot(g, 1, 0.11 + float * (0.29 - 0.22 * kick));
  lfOval(g, 0.03, 1.056, 0.642, 0.55, '#AC9AF4');
  lfOval(g, -0.032, 1.014, 0.606, 0.516, '#E2E4FF');
  lfOval(g, -0.076, 0.981, 0.535, 0.462, '#FEFDFF');
  // One blue tab and a single button on the white bib.
  owlFill(g, 'M-0.19 0.759 H0.19 L0.165 1.148 Q0 1.186 -0.165 1.148Z', '#087FDC');
  lfDisc(g, 0, 1.028, 0.097, '#3C3C9F');
  lfDisc(g, 0, 1.02, 0.078, '#FFBB38');
  lfStar(g, 0, 1.02, 0.071, '#FFFDDC');
  lfStroke(g, 'M-0.382 1.177 Q0 1.316 0.382 1.177', '#C0CAFF', 0.021);
  if (o.tether) {
    g.save(); g.translate(0.556, 1.134); g.rotate(0.1 * kick);
    lfStroke(g, 'M0 0 C0.93 0.55 2.06 0.18 1.94 -0.63 S2.01 -1.86 3.75 -1.37', '#E96B56', 0.056);
    lfStroke(g, 'M0 -0.012 C0.93 0.538 2.04 0.17 1.93 -0.63 S2.01 -1.87 3.75 -1.38', '#FFC46B', 0.021);
    g.restore();
  }
  lfDisc(g, 0.549, 1.131, 0.111, '#987AEC'); lfDisc(g, 0.556, 1.134, 0.068, '#FFC55B');
  owlWing(g, 1, 0.02 + float * (0.92 - 0.32 * kick));
  owlWing(g, -1, 0.02 + float * (0.48 + 0.26 * kick));
}
function owlHelmet(g, o) {
  // Clear round bubble, warm sunward rim, two white reflections and a soft lavender shadow.
  var i, a = o.horizon || 0;
  g.save(); g.translate(0, -0.066);
  lfDisc(g, 0.028, 0.035, 0.978, '#A592FA');
  lfDisc(g, 0, 0, 0.974, '#F6F9FF');
  lfDisc(g, 0, -0.018, 0.924, lfTint(g, -0.68, -0.68, 0.51, 0.7, ['#FFF16D', '#FFB51C', '#FF7847', '#F75289', '#AB65FF']));
  lfDisc(g, 0.046, 0.085, 0.789, lfTint(g, 0, -0.69, 0, 0.82, ['#6E2CA1', '#351974', '#412A9B', '#8083FF']));
  owlFill(g, 'M-0.877 0.234 Q-0.98 -0.408 -0.36 -0.828 Q-0.71 -0.41 -0.683 0.118 Q-0.74 0.297 -0.877 0.234Z', '#FFDE3E');
  lfStroke(g, 'M-0.829 0.217 Q-0.78 0.373 -0.675 0.469', '#FF9C26', 0.056);
  g.save(); g.translate(0, 0.181); g.scale(1.034, 1.034); owlHead(g, o); g.restore();
  g.save(); g.beginPath(); g.arc(0, -0.018, 0.924, 0, 6.284); g.clip();
  if (a) {
    g.globalAlpha = 0.69 * a;
    g.rotate(o.roll || 0);
    owlFill(g, 'M-1 0.675 Q0.05 0.27 1 0.343 V1 H-1Z', lfTint(g, 0, 0.3, 0, 0.76, ['rgba(63,199,248,.12)', '#74D6FF', '#6896FA']));
    lfStroke(g, 'M-1 0.675 Q0.05 0.27 1 0.343', '#DBFEFF', 0.013);
  }
  g.restore();
  lfStroke(g, 'M-0.46 -0.684 A0.79 0.79 0 0 1 0.103 -0.815', '#FFFFFF', 0.092);
  lfDisc(g, -0.616, -0.558, 0.069, '#FFF');
  lfStroke(g, 'M0.789 0.194 Q0.766 0.283 0.716 0.349', 'rgba(255,244,251,.6)', 0.036);
  // The collar cups the dome instead of adding side panels.
  owlFill(g, 'M-0.78 0.513 Q-0.902 0.652 -0.709 0.771 Q0 1.092 0.709 0.771 Q0.902 0.652 0.78 0.513 Q0 0.956 -0.78 0.513Z', '#A694F7');
  owlFill(g, 'M-0.762 0.465 Q-0.923 0.606 -0.73 0.727 Q0 1.022 0.73 0.727 Q0.923 0.606 0.762 0.465 Q0 0.909 -0.762 0.465Z', '#FFF');
  for (i = -1; i <= 1; i += 2) lfDisc(g, i * 0.692, 0.625, 0.062, '#0F9FF0');
  g.restore();
}
function owlDraw(g, o) {
  o = o || {};
  g.save();
  if (o.suit) { owlBodySuit(g, o); owlHelmet(g, o); }
  else {
    owlBodyBare(g);
    g.translate(0, 0.3); g.rotate(o.tilt || 0); g.translate(0, -0.3); owlHead(g, o, true);
  }
  g.restore();
}
