// Paints the backdrop once. CSS spins the finished bitmap, which is cheap.

const COLORS = ["#ff2e93", "#3a0f6e", "#ff8a1f", "#3a0f6e", "#29e7ff", "#3a0f6e"];
const ARMS = 18;
const STEPS = 160;

export function paintSwirl(canvas) {
  const context = canvas.getContext("2d");
  const center = canvas.width / 2;
  const reach = center * 1.05;

  // A point on a twisted, rippling edge. t runs from the middle (0) to the rim (1).
  const edge = (arm, t) => {
    const angle = (arm / ARMS) * Math.PI * 2 + t * 5 + Math.sin(t * 19) * 0.09;
    return [center + Math.cos(angle) * t * reach, center + Math.sin(angle) * t * reach];
  };

  for (let arm = 0; arm < ARMS; arm++) {
    context.beginPath();
    for (let step = 0; step <= STEPS; step++) context.lineTo(...edge(arm, step / STEPS));
    for (let step = STEPS; step >= 0; step--) context.lineTo(...edge(arm + 1, step / STEPS));
    context.fillStyle = COLORS[arm % COLORS.length];
    context.fill();
  }
}
