"use strict";

const CalibrationMarkers = (() => {
  const ratBody = new Path2D(
    "M-7,0 C-7,-4 -2,-5 2,-3.5 C2,-7 6,-6.5 6,-3 L9,-1 Q11,0 9,1 L5,3 C1,5 -7,5 -7,0 Z"
  );
  const ratTail = new Path2D("M-6,1 C-10,0 -9,6 -14,4");
  const robotWheels = new Path2D();
  robotWheels.roundRect(-5.5, -7, 10, 3.5, 1);
  robotWheels.roundRect(-5.5, 3.5, 10, 3.5, 1);
  const robotBody = new Path2D();
  robotBody.roundRect(-7, -5, 15, 10, 2.5);

  function drawRatIcon(ctx) {
    ctx.lineCap = "round";
    ctx.lineWidth = 3.4;
    ctx.stroke(ratTail);
    ctx.strokeStyle = "#31445f";
    ctx.lineWidth = 1.6;
    ctx.stroke(ratTail);
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 1.8;
    ctx.stroke(ratBody);
    ctx.fillStyle = "#31445f";
    ctx.fill(ratBody);
    ctx.fillStyle = "#fff";
    ctx.beginPath();
    ctx.arc(5.6, -1, 0.85, 0, 2 * Math.PI);
    ctx.fill();
  }

  function drawRobotIcon(ctx) {
    ctx.stroke(robotWheels);
    ctx.fillStyle = "#164354";
    ctx.fill(robotWheels);
    ctx.stroke(robotBody);
    ctx.fillStyle = "#087f8e";
    ctx.fill(robotBody);
    ctx.fillStyle = "#d6f2f3";
    ctx.beginPath();
    ctx.arc(-1.5, 0, 2.15, 0, 2 * Math.PI);
    ctx.fill();
    // A chevron points in the same direction as the robot's forward LiDAR ray.
    ctx.beginPath();
    ctx.moveTo(4.3, -2.3);
    ctx.lineTo(6.5, 0);
    ctx.lineTo(4.3, 2.3);
    ctx.lineWidth = 1.35;
    ctx.stroke();
  }

  function draw(ctx, x, y, heading = null) {
    ctx.save();
    ctx.translate(x, y);
    // Keep both silhouettes visible in a narrow comparison panel.
    const scale = Math.min(1.65, 360 / (ctx.canvas.clientWidth || 360));
    ctx.scale(scale, scale);
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 1.8;
    if (heading === null) {
      drawRatIcon(ctx);
    } else {
      ctx.rotate(-heading);
      drawRobotIcon(ctx);
    }
    ctx.restore();
  }

  return { draw };
})();
