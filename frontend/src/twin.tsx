import { useEffect, useRef, useState } from "react";
import * as T from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import type { Machine } from "./main";
import { Expand, Scan, Focus, Layers, Download } from "lucide-react";
export const colors: Record<string, string> = {
  Running: "#41ebba",
  Warning: "#ffc559",
  Critical: "#ff535f",
  Offline: "#c094ff",
  Maintenance: "#41baff",
  Stopped: "#91a4b2",
};
export default function Twin({
  machines,
  index,
  pick,
  paused,
}: {
  machines: Machine[];
  index: number;
  pick: (i: number) => void;
  paused: boolean;
}) {
  const host = useRef<HTMLDivElement>(null),
    data = useRef({ machines, index, paused }),
    view = useRef((_: number) => {}),
    [failed, fail] = useState(false);
  data.current = { machines, index, paused };
  useEffect(() => {
    const el = host.current!;
    let ren: T.WebGLRenderer;
    try {
      ren = new T.WebGLRenderer({ alpha: true, antialias: true });
    } catch {
      fail(true);
      return;
    }
    const canvas = ren.domElement;
    el.append(canvas);
    canvas.addEventListener("webglcontextlost", () => fail(true));
    const sc = new T.Scene(),
      cam = new T.OrthographicCamera(-10, 10, 10, -10, 0.1, 200),
      ctl = new OrbitControls(cam, canvas);
    ctl.maxPolarAngle = 1.51;
    ctl.enableDamping = true;
    ctl.minZoom = 0.7;
    ctl.maxZoom = 5;
    ren.setPixelRatio(Math.min(devicePixelRatio, 1.6));
    const sun = new T.DirectionalLight(0xfff4df, 2.5);
    sun.position.set(-5, 12, 8);
    sc.add(
      new T.HemisphereLight(0xdeeeff, 0x718294, 1.7),
      sun,
      new T.GridHelper(80, 80, 0x28384a, 0x1a2b3a),
    );
    const cube = new T.BoxGeometry(),
      cyl = new T.CylinderGeometry(0.5, 0.5, 1, 14),
      mats = new Map<string, T.MeshStandardMaterial>();
    const steel = "#879fb3",
      white = "#c1d2dc",
      dark = "#1e3144",
      black = "#0e1b28",
      gold = "#f89924",
      teal = "#38b9cf";
    function box(
      g: T.Object3D,
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number,
      c: string,
      round = false,
    ) {
      if (!mats.has(c))
        mats.set(
          c,
          new T.MeshStandardMaterial({
            color: c,
            roughness: 0.65,
            metalness: 0.18,
          }),
        );
      const b = new T.Mesh(round ? cyl : cube, mats.get(c));
      b.position.set(x, y, z);
      b.scale.set(w, h, d);
      g.add(b);
      return b;
    }
    const rig = machines.map((m, i) => {
      let g = new T.Group();
      g.position.set(((i % 3) - 1) * 6, 0, (Math.floor(i / 3) - 1.5) * 3.65);
      sc.add(g);
      box(g, 0, 0.05, 0, 5.86, 0.09, 3.5, "#324658");
      box(g, 0, 0.11, 0, 4.75, 0.06, 2.85, "#182733");
      for (let z of [-1.55, 1.55])
        box(g, 0, 0.12, z, 5.35, 0.025, 0.036, "#d6ac54");
      for (let x of [-2.6, 2.6]) {
        box(g, x, 0.13, 0, 0.04, 0.025, 3.1, gold);
        for (let j = 0; j < 5; j++)
          box(g, x + 0.16, 0.14, j * 0.42 - 0.8, 0.15, 0.02, 0.09, white);
      }
      let pivot = new T.Group();
      g.add(pivot);
      box(g, 0, 0.24, 0, 3.95, 0.23, 2, dark);
      if ([3, 10].includes(i)) {
        box(g, -1, 0.53, 0, 1.18, 0.55, 1.18, steel, true);
        pivot.position.set(-1, 0.85, 0);
        box(pivot, 0, 0, 0, 1, 0.38, 1, gold, true);
        box(pivot, -0.25, 0.69, 0, 0.48, 1.55, 0.56, gold).rotation.z = 0.35;
        box(pivot, -0.47, 1.35, 0, 0.68, 0.75, 0.68, black, true).rotation.x =
          1.57;
        box(pivot, 0.41, 1.52, 0, 1.94, 0.4, 0.43, gold).rotation.z = 0.13;
        box(pivot, 1.25, 1.34, 0, 0.38, 0.87, 0.36, steel);
        for (let x of [1.1, 1.4])
          box(pivot, x, 0.86, 0, 0.08, 0.37, 0.21, dark);
        box(g, 1.2, 0.55, 0, 1.2, 0.5, 1.5, steel);
      } else if ([5, 6, 7, 11].includes(i)) {
        for (let z of [-0.76, 0.76])
          box(g, 0, 0.66, z, 4.56, 0.36, 0.13, steel);
        for (let x = -2; x < 2.2; x += 0.3)
          box(g, x, 0.73, 0, 0.26, 1.42, 0.26, dark, true).rotation.x = 1.57;
        box(pivot, 0, 1.13, 0, 0.86, 0.56, 0.77, "#c78d5a");
        for (let z of [-0.96, 0.96])
          box(g, -0.9, 1.16, z, 0.52, 1.67, 0.24, white);
        box(g, -0.9, 2.03, 0, 0.55, 0.26, 2.18, i == 5 ? gold : teal);
      } else if ([2, 8].includes(i)) {
        for (let x of [-1.16, 0, 1.16]) {
          box(g, x, 1.16, 0, 1.08, 1.72, 1.08, steel, true);
          for (let y of [0.5, 1.72, 2.05])
            box(g, x, y, 0, 1.14, 0.13, 1.14, teal, true);
        }
        box(g, 0, 2.22, 0, 2.7, 0.16, 0.16, white);
      } else {
        box(g, 0, 1.25, 0, 3.75, 1.85, 1.79, white);
        box(g, -0.38, 1.28, 0.93, 2.59, 1.5, 0.13, dark);
        for (let x of [-0.96, 0.21]) {
          box(g, x, 1.5, 1.01, 1.02, 0.78, 0.04, "#245271");
          box(g, x + 0.45, 1.13, 1.07, 0.06, 0.6, 0.1, steel);
        }
        box(g, 1.38, 1.36, 1, 0.68, 1.05, 0.21, black);
        box(g, 1.38, 1.55, 1.13, 0.54, 0.41, 0.04, teal);
        box(g, -0.36, 2.23, 0, 2.66, 0.14, 1.42, steel);
        for (let j = 0; j < 7; j++)
          box(g, 1.89, 1.1 + j * 0.11, 0, 0.05, 0.05, 1.12, dark);
        box(g, 0, 0.48, 1, 3.73, 0.14, 0.1, i === 4 ? gold : teal);
      }
      const frame = new T.BoxHelper(
        box(g, 0, 0.16, 0, 5.56, 0.04, 3.25, "#324658"),
        0x4bffcd,
      );
      sc.add(frame);
      const tag = document.createElement("button");
      tag.className = "tag";
      tag.onclick = () => pick(i);
      el.append(tag);
      return { g, pivot, tag, frame };
    });
    function resize() {
      let w = el.clientWidth,
        h = el.clientHeight;
      ren.setSize(w, h);
      let a = Math.max(9, (12 * h) / w);
      cam.top = a;
      cam.bottom = -a;
      cam.left = (-a * w) / h;
      cam.right = -cam.left;
      cam.updateProjectionMatrix();
    }
    const ob = new ResizeObserver(resize);
    ob.observe(el);
    view.current = (v) => {
      ctl.target.copy(
        v === 1 ? rig[data.current.index].g.position : new T.Vector3(),
      );
      cam.position
        .copy(ctl.target)
        .add(v === 2 ? new T.Vector3(0, 30, 0.01) : new T.Vector3(11, 21, 29));
      cam.zoom = v === 1 ? 2.65 : v === 0 ? 1.12 : 1;
      cam.updateProjectionMatrix();
      ctl.update();
    };
    view.current(0);
    resize();
    let frame = 0,
      last = 0,
      t = 0;
    function draw(now: number) {
      frame = requestAnimationFrame(draw);
      if (now - last < 35) return;
      last = now;
      if (!data.current.paused) t += 0.04;
      ctl.update();
      cam.updateMatrixWorld();
      rig.forEach(({ g, pivot, tag, frame }, i) => {
        let m = data.current.machines[i],
          color = colors[m.state];
        frame.visible = i === data.current.index || m.state !== "Running";
        frame.material.color.set(color);
        if (m.load && !data.current.paused) {
          pivot.rotation.y = Math.sin(t) * 0.64;
          if ([5, 6, 7, 11].includes(i)) {
            pivot.rotation.y = 0;
            pivot.position.x = 1.45 * Math.sin(t);
          }
        }
        const pos = g.position
          .clone()
          .add(new T.Vector3(0, 2.7, 0))
          .project(cam);
        tag.style.left = (pos.x + 1) * 50 + "%";
        tag.style.top = (1 - pos.y) * 50 + "%";
        tag.style.color = color;
        tag.textContent = m.id;
        tag.title = m.state + " • " + m.temp + " °C";
      });
      ren.render(sc, cam);
    }
    draw(0);
    const ray = new T.Raycaster();
    canvas.onclick = (e) => {
      let a = canvas.getBoundingClientRect();
      ray.setFromCamera(
        new T.Vector2(
          ((e.clientX - a.left) / a.width) * 2 - 1,
          1 - ((e.clientY - a.top) / a.height) * 2,
        ),
        cam,
      );
      let hit = ray.intersectObjects(rig.map((r) => r.g))[0];
      if (hit) pick(rig.findIndex((r) => r.g.getObjectById(hit.object.id)));
    };
    return () => {
      cancelAnimationFrame(frame);
      ob.disconnect();
      ctl.dispose();
      sc.traverse((o) => {
        if (o instanceof T.Mesh || o instanceof T.Line) o.geometry.dispose();
      });
      mats.forEach((m) => m.dispose());
      ren.dispose();
      el.replaceChildren();
    };
  }, []);
  return (
    <section className="twin">
      <header>
        Factory floor{" "}
        <small>
          {failed ? "2D" : "3D"} / {machines.length} assets
        </small>
        <span />
        <button title="Focus equipment" onClick={() => view.current(1)}>
          <Focus />
        </button>
        <button title="Top view" onClick={() => view.current(2)}>
          <Layers />
        </button>
        <button title="Reset camera" onClick={() => view.current(0)}>
          <Scan />
        </button>
        <button
          title="Fullscreen"
          onClick={(e) =>
            document.fullscreenElement
              ? document.exitFullscreen()
              : e.currentTarget.parentElement?.parentElement?.requestFullscreen()
          }
        >
          <Expand />
        </button>
        <a title="Export OpenUSD" href="/api/v1/digital-twin/export">
          <Download />
        </a>
      </header>
      <div ref={host} className="viewport">
        {failed && (
          <div className="map">
            {machines.map((m, i) => (
              <button
                key={i}
                style={{ color: colors[m.state] }}
                onClick={() => pick(i)}
              >
                {m.id}
                <br />
                {m.state}
              </button>
            ))}
          </div>
        )}
      </div>
      <footer>
        {Object.entries(colors).map(([k, c]) => (
          <small key={k}>
            <b style={{ color: c }}>●</b> {k}
          </small>
        ))}
      </footer>
    </section>
  );
}
