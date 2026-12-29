/* =====================================================================
   DAILYPOST365 V113.0 — PROCEDURAL 3D ENGINEERING & SPORTS LAB ENGINE
   100% Copyright-Free, 0 KB External Assets, Lazy-Mounted (1 WebGL/Page)
   - 5 Distinct Oil & Gas 3D Units (Full Plant, Distillation+Flare,
     Cryogenic LNG+Cold Box, Cutaway 3-Phase Separator+Pipe Rack,
     Control Complex+Helideck+Helicopter) + Day/Sunset/Night Lighting
   - Lush Green 3D Cricket Stadium & Bowler Field-Setting Visualizer
   - Lush Green 3D Football Stadium & Tactical Formation Visualizer
   - Homepage 3-in-1 Interactive 3D Showcase Switcher
   ===================================================================== */

(function () {
    var api = {};
    window.DP365_3D = api;

    function createOrbitStage(canvas, opts) {
        var scene = new THREE.Scene();
        var w = canvas.clientWidth || 900;
        var h = canvas.clientHeight || 500;
        var camera = new THREE.PerspectiveCamera(45, w / h, 0.5, 500);
        var renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
        renderer.setSize(w, h);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));

        var ambient = new THREE.AmbientLight(0x94a3b8, 0.9);
        var hemi = new THREE.HemisphereLight(0xbae6fd, 0x0f172a, 0.75);
        var sun = new THREE.DirectionalLight(0xfff7ed, 1.35);
        sun.position.set(48, 72, 42);
        var rim = new THREE.DirectionalLight(0x38bdf8, 0.7);
        rim.position.set(-45, 36, -38);
        scene.add(ambient, hemi, sun, rim);

        var orbit = { theta: opts.theta || 0.72, phi: opts.phi || 0.98, radius: opts.radius || 58, tx: 0, ty: opts.ty || 4, tz: 0 };
        var goal = { theta: orbit.theta, phi: orbit.phi, radius: orbit.radius, tx: 0, ty: orbit.ty, tz: 0 };
        var state = { autoSpin: true, sky: opts.defaultSky || 'night', dragging: false, px: 0, py: 0 };

        function applySky(mode, shellEl) {
            state.sky = mode;
            if (shellEl) {
                shellEl.classList.remove('sky-day', 'sky-sunset');
                if (mode === 'day') shellEl.classList.add('sky-day');
                else if (mode === 'sunset') shellEl.classList.add('sky-sunset');
            }
            if (mode === 'day') {
                ambient.color.setHex(0xe2e8f0); ambient.intensity = 1.15;
                hemi.color.setHex(0xe0f2fe); hemi.groundColor.setHex(0x1e3a5f); hemi.intensity = 1.05;
                sun.color.setHex(0xfffbeb); sun.intensity = 1.55; sun.position.set(55, 85, 45);
                rim.color.setHex(0x38bdf8); rim.intensity = 0.55;
            } else if (mode === 'sunset') {
                ambient.color.setHex(0xfdba74); ambient.intensity = 0.85;
                hemi.color.setHex(0xf97316); hemi.groundColor.setHex(0x1e1b4b); hemi.intensity = 0.85;
                sun.color.setHex(0xfb923c); sun.intensity = 1.65; sun.position.set(-60, 26, 40);
                rim.color.setHex(0x38bdf8); rim.intensity = 0.7;
            } else {
                ambient.color.setHex(0x64748b); ambient.intensity = 0.9;
                hemi.color.setHex(0x38bdf8); hemi.groundColor.setHex(0x020617); hemi.intensity = 0.68;
                sun.color.setHex(0xe0f2fe); sun.intensity = 1.15; sun.position.set(40, 68, 38);
                rim.color.setHex(0x00d2ff); rim.intensity = 0.9;
            }
        }

        function onDown(x, y) { state.dragging = true; state.px = x; state.py = y; state.autoSpin = false; canvas.style.cursor = 'grabbing'; }
        function onMove(x, y) {
            if (!state.dragging) return;
            goal.theta -= (x - state.px) * 0.008;
            goal.phi = Math.max(0.28, Math.min(1.42, goal.phi - (y - state.py) * 0.006));
            state.px = x; state.py = y;
        }
        function onUp() { state.dragging = false; canvas.style.cursor = 'grab'; }

        canvas.addEventListener('mousedown', function (e) { onDown(e.clientX, e.clientY); });
        window.addEventListener('mousemove', function (e) { onMove(e.clientX, e.clientY); }, { passive: true });
        window.addEventListener('mouseup', onUp);
        canvas.addEventListener('touchstart', function (e) { if (e.touches[0]) onDown(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
        canvas.addEventListener('touchmove', function (e) { if (e.touches[0]) onMove(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
        canvas.addEventListener('touchend', onUp);
        canvas.addEventListener('wheel', function (e) {
            e.preventDefault();
            goal.radius = Math.max(18, Math.min(115, goal.radius + e.deltaY * 0.03));
        }, { passive: false });

        window.addEventListener('resize', function () {
            if (!canvas.clientWidth || !canvas.clientHeight) return;
            camera.aspect = canvas.clientWidth / canvas.clientHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(canvas.clientWidth, canvas.clientHeight);
        }, { passive: true });

        return {
            scene: scene, camera: camera, renderer: renderer,
            orbit: orbit, goal: goal, state: state, applySky: applySky,
            updateCamera: function () {
                if (state.autoSpin) goal.theta += 0.003;
                orbit.theta += (goal.theta - orbit.theta) * 0.075;
                orbit.phi += (goal.phi - orbit.phi) * 0.075;
                orbit.radius += (goal.radius - orbit.radius) * 0.075;
                orbit.tx += (goal.tx - orbit.tx) * 0.075;
                orbit.ty += (goal.ty - orbit.ty) * 0.075;
                orbit.tz += (goal.tz - orbit.tz) * 0.075;
                camera.position.set(
                    orbit.tx + orbit.radius * Math.sin(orbit.phi) * Math.sin(orbit.theta),
                    orbit.ty + orbit.radius * Math.cos(orbit.phi),
                    orbit.tz + orbit.radius * Math.sin(orbit.phi) * Math.cos(orbit.theta)
                );
                camera.lookAt(orbit.tx, orbit.ty, orbit.tz);
            }
        };
    }

    // Procedural Canvas Textures (0 KB external files, crisp mowed turf & steel deck)
    function makeGrassTexture(mode) {
        var c = document.createElement('canvas');
        c.width = 512; c.height = 512;
        var ctx = c.getContext('2d');
        for (var i = 0; i < 16; i++) {
            ctx.fillStyle = (i % 2 === 0) ? '#15803d' : '#16a34a';
            ctx.fillRect(0, i * 32, 512, 32);
        }
        if (mode === 'football') {
            ctx.strokeStyle = 'rgba(255,255,255,0.92)';
            ctx.lineWidth = 4;
            ctx.strokeRect(24, 24, 464, 464);
            ctx.beginPath(); ctx.moveTo(24, 256); ctx.lineTo(488, 256); ctx.stroke();
            ctx.beginPath(); ctx.arc(256, 256, 52, 0, Math.PI * 2); ctx.stroke();
            ctx.strokeRect(136, 24, 240, 88); ctx.strokeRect(190, 24, 132, 34);
            ctx.strokeRect(136, 400, 240, 88); ctx.strokeRect(190, 454, 132, 34);
        } else if (mode === 'cricket') {
            ctx.strokeStyle = 'rgba(255,255,255,0.88)';
            ctx.lineWidth = 3;
            ctx.beginPath(); ctx.arc(256, 256, 232, 0, Math.PI * 2); ctx.stroke();
            ctx.setLineDash([8, 6]);
            ctx.beginPath(); ctx.arc(256, 256, 118, 0, Math.PI * 2); ctx.stroke();
            ctx.setLineDash([]);
        }
        var tex = new THREE.CanvasTexture(c);
        tex.anisotropy = 4;
        return tex;
    }

    function makeDeckTexture() {
        var c = document.createElement('canvas');
        c.width = 256; c.height = 256;
        var ctx = c.getContext('2d');
        ctx.fillStyle = '#1e293b';
        ctx.fillRect(0, 0, 256, 256);
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 2;
        for (var i = 0; i <= 256; i += 32) {
            ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i, 256); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(0, i); ctx.lineTo(256, i); ctx.stroke();
        }
        ctx.fillStyle = 'rgba(245,158,11,0.16)';
        ctx.fillRect(0, 120, 256, 16);
        var tex = new THREE.CanvasTexture(c);
        tex.wrapS = THREE.RepeatWrapping; tex.wrapT = THREE.RepeatWrapping;
        tex.repeat.set(4, 2);
        return tex;
    }

    // Shared Materials for Oil & Gas Models
    function oilGasMats() {
        return {
            hull: new THREE.MeshStandardMaterial({ color: 0x162235, metalness: 0.65, roughness: 0.45 }),
            deck: new THREE.MeshStandardMaterial({ map: makeDeckTexture(), metalness: 0.55, roughness: 0.5 }),
            steelDark: new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.75, roughness: 0.35 }),
            steelBright: new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.85, roughness: 0.22 }),
            white: new THREE.MeshStandardMaterial({ color: 0xf1f5f9, metalness: 0.25, roughness: 0.35 }),
            safetyYellow: new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.45, roughness: 0.4 }),
            redHot: new THREE.MeshStandardMaterial({ color: 0xef4444, emissive: 0x7f1d1d, metalness: 0.5, roughness: 0.35 }),
            pipeOil: new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0x451a03, metalness: 0.6, roughness: 0.3 }),
            pipeGas: new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x082f49, metalness: 0.6, roughness: 0.3 }),
            pipeWater: new THREE.MeshStandardMaterial({ color: 0x22c55e, emissive: 0x052e16, metalness: 0.55, roughness: 0.35 }),
            ocean: new THREE.MeshStandardMaterial({ color: 0x0369a1, metalness: 0.5, roughness: 0.25, transparent: true, opacity: 0.88 }),
            glass: new THREE.MeshStandardMaterial({ color: 0xbae6fd, transparent: true, opacity: 0.28, metalness: 0.2, roughness: 0.1 }),
            crudeFluid: new THREE.MeshStandardMaterial({ color: 0xd97706, transparent: true, opacity: 0.82, roughness: 0.2 }),
            waterFluid: new THREE.MeshStandardMaterial({ color: 0x0284c7, transparent: true, opacity: 0.82, roughness: 0.15 }),
            gasMist: new THREE.MeshBasicMaterial({ color: 0x7dd3fc, transparent: true, opacity: 0.35 }),
        };
    }

    function addPerimeterRails(group, w, d, y, mat) {
        // THIN edge curbs only — NEVER covers the deck floor!
        var t = 0.35, h = 0.55;
        var front = new THREE.Mesh(new THREE.BoxGeometry(w, h, t), mat); front.position.set(0, y, d / 2); group.add(front);
        var back = front.clone(); back.position.set(0, y, -d / 2); group.add(back);
        var left = new THREE.Mesh(new THREE.BoxGeometry(t, h, d), mat); left.position.set(-w / 2, y, 0); group.add(left);
        var right = left.clone(); right.position.set(w / 2, y, 0); group.add(right);
    }

    // =========================================================================
    // 5 COMPLETELY DISTINCT 3D OIL & GAS MODELS
    // =========================================================================
    function buildFullPlantModel(M) {
        var g = new THREE.Group();
        var anims = [];
        // Ocean wave surface
        var ocean = new THREE.Mesh(new THREE.PlaneGeometry(180, 180, 24, 24), M.ocean);
        ocean.rotation.x = -Math.PI / 2; ocean.position.y = -4.5; g.add(ocean);

        // FPSO Ship-Shaped Steel Hull + Grated Dark Deck
        var hull = new THREE.Mesh(new THREE.BoxGeometry(52, 5.2, 22), M.hull);
        hull.position.y = -2.2; g.add(hull);
        var bow = new THREE.Mesh(new THREE.CylinderGeometry(11, 9.5, 5.2, 6), M.hull);
        bow.position.set(-26, -2.2, 0); g.add(bow);
        var deck = new THREE.Mesh(new THREE.BoxGeometry(50, 0.5, 20.8), M.deck);
        deck.position.y = 0.6; g.add(deck);
        addPerimeterRails(g, 50.2, 21.0, 1.05, M.safetyYellow);

        // Bow Internal Turret Mooring Cylinder
        var turret = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.6, 5.5, 16), M.safetyYellow);
        turret.position.set(-25, 2.2, 0); g.add(turret);

        // Mid-Ship Process Train (Compact Distillation + Separators + 3 Moss LNG Spheres)
        [-15, -10.5].forEach(function (x, i) {
            var h = i === 0 ? 14 : 11;
            var col = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, h, 16), M.steelBright);
            col.position.set(x, h / 2 + 0.8, -4.5); g.add(col);
            var ring = new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.1, 8, 20), M.safetyYellow);
            ring.rotation.x = Math.PI / 2; ring.position.set(x, h * 0.65, -4.5); g.add(ring);
        });
        [-12, -5].forEach(function (x) {
            var sep = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 5.5, 14), M.steelBright);
            sep.rotation.z = Math.PI / 2; sep.position.set(x, 2.4, 4.8); g.add(sep);
        });
        [1, 7.5, 14].forEach(function (x) {
            var sphere = new THREE.Mesh(new THREE.SphereGeometry(2.7, 20, 16), M.white);
            sphere.position.set(x, 4.2, -3.5); g.add(sphere);
            var eq = new THREE.Mesh(new THREE.TorusGeometry(2.76, 0.12, 8, 24), M.pipeGas);
            eq.rotation.x = Math.PI / 2; eq.position.set(x, 4.2, -3.5); g.add(eq);
        });

        // Overhead Pipe Spine + Animated Pulses
        var pipeA = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 34, 10), M.pipeOil);
        pipeA.rotation.z = Math.PI / 2; pipeA.position.set(-1, 5.6, 0.6); g.add(pipeA);
        var pipeB = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 34, 10), M.pipeGas);
        pipeB.rotation.z = Math.PI / 2; pipeB.position.set(-1, 5.6, 1.6); g.add(pipeB);
        var pulses = [];
        for (var k = 0; k < 5; k++) {
            var p = new THREE.Mesh(new THREE.SphereGeometry(0.42, 8, 8), new THREE.MeshBasicMaterial({ color: k % 2 ? 0x38bdf8 : 0xfde047 }));
            p.position.set(-16 + k * 7, 5.6, k % 2 ? 1.6 : 0.6);
            g.add(p); pulses.push(p);
        }

        // Aft Living Quarters + Helideck
        var lq = new THREE.Mesh(new THREE.BoxGeometry(8.5, 7.5, 14), M.white);
        lq.position.set(20.5, 4.4, 1.2); g.add(lq);
        var win = new THREE.Mesh(new THREE.BoxGeometry(0.3, 1.1, 10), new THREE.MeshBasicMaterial({ color: 0x38bdf8 }));
        win.position.set(16.2, 6.2, 1.2); g.add(win);
        var hpad = new THREE.Mesh(new THREE.CylinderGeometry(4.4, 4.4, 0.4, 8), new THREE.MeshStandardMaterial({ color: 0x0f766e, roughness: 0.6 }));
        hpad.position.set(22.5, 8.5, 1.2); g.add(hpad);
        var hring = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.14, 8, 24), M.safetyYellow);
        hring.rotation.x = Math.PI / 2; hring.position.set(22.5, 8.75, 1.2); g.add(hring);

        // Angled Flare Boom + Flame
        var boom = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.75, 22, 8), M.steelDark);
        boom.position.set(-22, 10.5, -9); boom.rotation.z = 0.42; g.add(boom);
        var flame = new THREE.Mesh(new THREE.ConeGeometry(1.3, 4.0, 10), new THREE.MeshBasicMaterial({ color: 0xff7b00 }));
        flame.position.set(-26.4, 21.3, -9); g.add(flame);
        var flLight = new THREE.PointLight(0xff7b00, 2.8, 45);
        flLight.position.set(-26.4, 22, -9); g.add(flLight);

        anims.push(function (t) {
            var fl = 1 + Math.sin(t * 13) * 0.16;
            flame.scale.set(fl, fl * 1.15, fl);
            flLight.intensity = 2.2 + fl * 0.9;
            for (var i = 0; i < pulses.length; i++) {
                pulses[i].position.x += 0.12;
                if (pulses[i].position.x > 16) pulses[i].position.x = -16;
            }
        });
        return { group: g, anims: anims, cam: { theta: 0.7, phi: 1.0, radius: 60, ty: 4 } };
    }

    function buildDistillationModel(M) {
        var g = new THREE.Group();
        var anims = [];
        var base = new THREE.Mesh(new THREE.BoxGeometry(36, 1.2, 24), M.deck);
        base.position.y = -0.6; g.add(base);
        addPerimeterRails(g, 36.2, 24.2, 0.25, M.safetyYellow);

        // Giant Multi-Stage Fractional Distillation Column (Heat-Gradient Glow Bands!)
        var col = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 3.1, 24, 28), M.steelBright);
        col.position.set(-6, 12, 0); g.add(col);
        var dome = new THREE.Mesh(new THREE.SphereGeometry(2.8, 20, 14), M.steelBright);
        dome.position.set(-6, 24, 0); g.add(dome);

        // Thermal fractionation tray rings (Red-Hot Crude Base -> Amber Kerosene -> Cyan Overhead Naphtha)
        var trayColors = [0xef4444, 0xf97316, 0xf59e0b, 0xeab308, 0x38bdf8, 0x7dd3fc];
        for (var i = 0; i < 6; i++) {
            var y = 3.5 + i * 3.5;
            var glowBand = new THREE.Mesh(
                new THREE.TorusGeometry(3.05, 0.18, 8, 28),
                new THREE.MeshBasicMaterial({ color: trayColors[i] })
            );
            glowBand.rotation.x = Math.PI / 2; glowBand.position.set(-6, y, 0); g.add(glowBand);
            var catwalk = new THREE.Mesh(new THREE.TorusGeometry(3.85, 0.12, 8, 28), M.safetyYellow);
            catwalk.rotation.x = Math.PI / 2; catwalk.position.set(-6, y - 0.5, 0); g.add(catwalk);
        }

        // Side Reboiler + Reflux Condenser Drum + Curved Overhead Vapor Pipe
        var reboiler = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, 6.5, 16), M.redHot);
        reboiler.rotation.z = Math.PI / 2; reboiler.position.set(1.5, 3.0, 2.5); g.add(reboiler);
        var reflux = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 7.5, 16), M.pipeGas);
        reflux.rotation.z = Math.PI / 2; reflux.position.set(3.5, 6.5, -3.5); g.add(reflux);
        var vaporUp = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 10, 12), M.pipeGas);
        vaporUp.position.set(-6, 28, 0); g.add(vaporUp);
        var vaporHoriz = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 10.5, 12), M.pipeGas);
        vaporHoriz.rotation.z = Math.PI / 2; vaporHoriz.position.set(-1, 32.8, 0); g.add(vaporHoriz);
        var vaporDrop = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 26, 12), M.pipeGas);
        vaporDrop.position.set(4, 19.8, -1.8); g.add(vaporDrop);

        // Dedicated 4-Leg Lattice Derrick Flare Stack + Knockout Drum
        var koDrum = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 6.2, 16), M.steelDark);
        koDrum.rotation.z = Math.PI / 2; koDrum.position.set(11.5, 2.2, 4.5); g.add(koDrum);
        var flarePipe = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.8, 29, 14), M.steelDark);
        flarePipe.position.set(12, 14.5, -2); g.add(flarePipe);
        // 4 Derrick Legs
        [[-1.8, -1.8], [1.8, -1.8], [-1.8, 1.8], [1.8, 1.8]].forEach(function (off) {
            var leg = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.22, 24, 6), M.safetyYellow);
            leg.position.set(12 + off[0] * 0.65, 12, -2 + off[1] * 0.65);
            leg.rotation.z = off[0] * 0.04; leg.rotation.x = -off[1] * 0.04;
            g.add(leg);
        });
        var flameOuter = new THREE.Mesh(new THREE.ConeGeometry(2.1, 6.2, 14), new THREE.MeshBasicMaterial({ color: 0xff6b00 }));
        flameOuter.position.set(12, 31.8, -2); g.add(flameOuter);
        var flameInner = new THREE.Mesh(new THREE.ConeGeometry(1.1, 3.8, 12), new THREE.MeshBasicMaterial({ color: 0xfef08a }));
        flameInner.position.set(12, 31.0, -2); g.add(flameInner);
        var fLight = new THREE.PointLight(0xff6b00, 4.0, 65);
        fLight.position.set(12, 32.5, -2); g.add(fLight);

        // Rising thermal sparks
        var sparks = [];
        for (var s = 0; s < 14; s++) {
            var sp = new THREE.Mesh(new THREE.SphereGeometry(0.22, 6, 6), new THREE.MeshBasicMaterial({ color: 0xfde047 }));
            sp.position.set(12 + (Math.random() - 0.5) * 2.5, 30 + Math.random() * 8, -2 + (Math.random() - 0.5) * 2.5);
            g.add(sp); sparks.push(sp);
        }

        anims.push(function (t) {
            var fl = 1 + Math.sin(t * 15) * 0.18 + Math.cos(t * 24) * 0.08;
            flameOuter.scale.set(fl, 0.9 + fl * 0.25, fl);
            flameInner.scale.set(fl * 0.9, fl, fl * 0.9);
            fLight.intensity = 3.2 + fl * 1.4;
            for (var i = 0; i < sparks.length; i++) {
                sparks[i].position.y += 0.11;
                if (sparks[i].position.y > 40) sparks[i].position.y = 30.5;
            }
        });
        return { group: g, anims: anims, cam: { theta: 0.48, phi: 1.04, radius: 52, ty: 14 } };
    }

    function buildLngTankModel(M) {
        var g = new THREE.Group();
        var anims = [];
        var base = new THREE.Mesh(new THREE.BoxGeometry(40, 1.2, 26), M.deck);
        base.position.y = -0.6; g.add(base);
        addPerimeterRails(g, 40.2, 26.2, 0.25, M.pipeGas);

        // Full-Containment Double-Wall Cylindrical Cryogenic LNG Tank (-162°C)
        var tankWall = new THREE.Mesh(new THREE.CylinderGeometry(7.8, 7.8, 12.5, 32), M.white);
        tankWall.position.set(-9, 6.25, 0); g.add(tankWall);
        var tankDome = new THREE.Mesh(new THREE.SphereGeometry(7.8, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.42), M.white);
        tankDome.position.set(-9, 10.6, 0); g.add(tankDome);
        // Frosted Cryo Insulation Rings
        [3, 7, 11].forEach(function (y) {
            var band = new THREE.Mesh(new THREE.TorusGeometry(7.92, 0.16, 8, 36), M.pipeGas);
            band.rotation.x = Math.PI / 2; band.position.set(-9, y, 0); g.add(band);
        });
        // Spiral Exterior Stairway around LNG Tank
        for (var st = 0; st < 28; st++) {
            var ang = st * 0.22;
            var step = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.18, 0.65), M.safetyYellow);
            step.position.set(-9 + Math.cos(ang) * 8.35, 0.6 + st * 0.44, Math.sin(ang) * 8.35);
            step.rotation.y = -ang;
            g.add(step);
        }

        // Main Cryogenic Heat Exchanger (MCHE) "Cold Box"
        var coldBox = new THREE.Mesh(new THREE.BoxGeometry(6.8, 18.5, 6.8), new THREE.MeshStandardMaterial({ color: 0xe0f2fe, metalness: 0.4, roughness: 0.25 }));
        coldBox.position.set(5.5, 9.25, -2); g.add(coldBox);
        var cbFrame = new THREE.Mesh(new THREE.BoxGeometry(7.1, 18.7, 7.1), new THREE.MeshBasicMaterial({ color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.35 }));
        cbFrame.position.set(5.5, 9.25, -2); g.add(cbFrame);

        // BOG Compressor Skid + Insulated Frosted Transfer Manifold + Marine Loading Arms
        var skid = new THREE.Mesh(new THREE.BoxGeometry(8, 3.2, 5.5), M.steelDark);
        skid.position.set(14.5, 1.6, 4.5); g.add(skid);
        var bridgePipe = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 16, 12), M.pipeGas);
        bridgePipe.rotation.z = Math.PI / 2; bridgePipe.position.set(-1, 12.2, -1); g.add(bridgePipe);

        // 2 Articulated Marine Loading Arms
        [12, 15.5].forEach(function (ax) {
            var post = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.42, 7.5, 10), M.steelBright);
            post.position.set(ax, 3.75, -6); g.add(post);
            var arm = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 6.2, 10), M.pipeGas);
            arm.position.set(ax, 8.6, -8.2); arm.rotation.x = 0.85; g.add(arm);
        });

        // Drifting Cryogenic Vapor Frost Particles (-162°C)
        var mist = [];
        for (var m = 0; m < 26; m++) {
            var pt = new THREE.Mesh(new THREE.SphereGeometry(0.32, 8, 8), M.gasMist);
            pt.position.set((Math.random() - 0.5) * 26, 2 + Math.random() * 14, (Math.random() - 0.5) * 14);
            g.add(pt); mist.push(pt);
        }
        anims.push(function (t) {
            for (var i = 0; i < mist.length; i++) {
                mist[i].position.y += 0.03;
                mist[i].position.x += Math.sin(t + i) * 0.02;
                if (mist[i].position.y > 17) mist[i].position.y = 2;
            }
        });
        return { group: g, anims: anims, cam: { theta: 0.58, phi: 1.0, radius: 48, ty: 8 } };
    }

    function buildSeparatorModel(M) {
        var g = new THREE.Group();
        var anims = [];
        var base = new THREE.Mesh(new THREE.BoxGeometry(38, 1.2, 24), M.deck);
        base.position.y = -0.6; g.add(base);
        addPerimeterRails(g, 38.2, 24.2, 0.25, M.safetyYellow);

        // Hero Cutaway 3-Phase Horizontal Production Separator (Water / Oil / Gas Layers Visible Inside!)
        var sepShellBack = new THREE.Mesh(new THREE.CylinderGeometry(4.2, 4.2, 18, 28, 1, true, Math.PI, Math.PI), M.steelBright);
        sepShellBack.rotation.z = Math.PI / 2; sepShellBack.position.set(-4, 6.2, 3.5); g.add(sepShellBack);
        var sepGlassFront = new THREE.Mesh(new THREE.CylinderGeometry(4.22, 4.22, 18, 28, 1, true, 0, Math.PI), M.glass);
        sepGlassFront.rotation.z = Math.PI / 2; sepGlassFront.position.set(-4, 6.2, 3.5); g.add(sepGlassFront);
        [-13, 5].forEach(function (ex) {
            var cap = new THREE.Mesh(new THREE.SphereGeometry(4.2, 20, 16), M.steelBright);
            cap.position.set(ex, 6.2, 3.5); g.add(cap);
        });
        // Heavy Steel Saddle Cradles
        [-10, 2].forEach(function (sx) {
            var cradle = new THREE.Mesh(new THREE.BoxGeometry(1.4, 4.0, 6.5), M.steelDark);
            cradle.position.set(sx, 2.0, 3.5); g.add(cradle);
        });

        // Visible Internal 3-Phase Fluid Layers!
        var waterLayer = new THREE.Mesh(new THREE.BoxGeometry(11.5, 1.8, 5.2), M.waterFluid);
        waterLayer.position.set(-6.5, 3.6, 3.5); g.add(waterLayer);
        var oilLayer = new THREE.Mesh(new THREE.BoxGeometry(11.5, 1.6, 5.8), M.crudeFluid);
        oilLayer.position.set(-6.5, 5.3, 3.5); g.add(oilLayer);
        // Internal Steel Weir Plate + Oil Bucket Compartment
        var weir = new THREE.Mesh(new THREE.BoxGeometry(0.35, 3.8, 6.0), M.safetyYellow);
        weir.position.set(-0.5, 4.4, 3.5); g.add(weir);
        var oilBucket = new THREE.Mesh(new THREE.BoxGeometry(4.8, 2.4, 5.5), M.crudeFluid);
        oilBucket.position.set(2.2, 4.0, 3.5); g.add(oilBucket);
        // Internal Demister Mesh Pad (Top Right Gas Outlet)
        var demister = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.4, 4.8), new THREE.MeshStandardMaterial({ color: 0x38bdf8, wireframe: true }));
        demister.position.set(2.5, 8.6, 3.5); g.add(demister);

        // 2-Tier Overhead Steel Portal-Frame Pipe Rack + Flanged Valves + Animated Pulses
        for (var rx = -14; rx <= 14; rx += 7) {
            var pL = new THREE.Mesh(new THREE.BoxGeometry(0.5, 9.5, 0.5), M.steelDark); pL.position.set(rx, 4.75, -7.5); g.add(pL);
            var pR = pL.clone(); pR.position.set(rx, 4.75, -2.5); g.add(pR);
            var beam1 = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.45, 5.6), M.safetyYellow); beam1.position.set(rx, 5.8, -5); g.add(beam1);
            var beam2 = beam1.clone(); beam2.position.set(rx, 9.2, -5); g.add(beam2);
        }
        var p1 = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 32, 12), M.pipeOil); p1.rotation.z = Math.PI / 2; p1.position.set(0, 6.4, -6.2); g.add(p1);
        var p2 = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 32, 12), M.pipeWater); p2.rotation.z = Math.PI / 2; p2.position.set(0, 6.4, -3.8); g.add(p2);
        var p3 = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 32, 12), M.pipeGas); p3.rotation.z = Math.PI / 2; p3.position.set(0, 9.8, -5.0); g.add(p3);

        // Flanged Red Handwheel Valves
        [-7, 7].forEach(function (vx) {
            var wheel = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.12, 8, 18), M.redHot);
            wheel.position.set(vx, 7.6, -6.2); g.add(wheel);
        });

        var pulses = [];
        [{ y: 6.4, z: -6.2, c: 0xfde047, d: 1 }, { y: 6.4, z: -3.8, c: 0x39ff14, d: -1 }, { y: 9.8, z: -5.0, c: 0x38bdf8, d: 1 }].forEach(function (ln) {
            for (var k = 0; k < 4; k++) {
                var orb = new THREE.Mesh(new THREE.SphereGeometry(0.62, 10, 10), new THREE.MeshBasicMaterial({ color: ln.c }));
                orb.position.set(-14 + k * 9, ln.y, ln.z); orb.userData = { d: ln.d };
                g.add(orb); pulses.push(orb);
            }
        });
        anims.push(function () {
            for (var i = 0; i < pulses.length; i++) {
                pulses[i].position.x += pulses[i].userData.d * 0.14;
                if (pulses[i].position.x > 15) pulses[i].position.x = -15;
                if (pulses[i].position.x < -15) pulses[i].position.x = 15;
            }
        });
        return { group: g, anims: anims, cam: { theta: 0.32, phi: 1.08, radius: 44, ty: 5.5 } };
    }

    function buildControlHelideckModel(M) {
        var g = new THREE.Group();
        var anims = [];
        var ocean = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), M.ocean);
        ocean.rotation.x = -Math.PI / 2; ocean.position.y = -4; g.add(ocean);

        var base = new THREE.Mesh(new THREE.BoxGeometry(36, 1.4, 24), M.deck);
        base.position.y = -0.5; g.add(base);
        addPerimeterRails(g, 36.2, 24.2, 0.4, M.safetyYellow);

        // Multi-Deck Offshore Control & Accommodation Block
        var block = new THREE.Mesh(new THREE.BoxGeometry(16, 12, 13), M.white);
        block.position.set(-4, 6.2, 0); g.add(block);
        // 4 Illuminated SCADA Control & Living Deck Window Strips
        [2.6, 5.4, 8.2, 10.6].forEach(function (wy, idx) {
            var wMat = new THREE.MeshBasicMaterial({ color: idx === 3 ? 0x38bdf8 : 0xfef08a });
            var strip = new THREE.Mesh(new THREE.BoxGeometry(13.5, 0.9, 0.2), wMat);
            strip.position.set(-4, wy, 6.55); g.add(strip);
        });
        // Rooftop Radar Mast & Spinning Scanner
        var mast = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.45, 7, 10), M.steelBright);
        mast.position.set(-8, 15.5, -2); g.add(mast);
        var radome = new THREE.Mesh(new THREE.SphereGeometry(1.4, 16, 12), M.white);
        radome.position.set(-3, 13.5, -3); g.add(radome);
        var radarBar = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.35, 0.45), M.safetyYellow);
        radarBar.position.set(-8, 19.1, -2); g.add(radarBar);

        // Offshore Lattice Pedestal Crane
        var cranePed = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.4, 6, 12), M.safetyYellow);
        cranePed.position.set(-14, 3.2, 7.5); g.add(cranePed);
        var craneCab = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.2, 2.6), M.safetyYellow);
        craneCab.position.set(-14, 7.0, 7.5); g.add(craneCab);
        var craneBoom = new THREE.Mesh(new THREE.BoxGeometry(0.7, 14, 0.7), M.safetyYellow);
        craneBoom.position.set(-14, 12.2, 11.8); craneBoom.rotation.x = 0.65; g.add(craneBoom);

        // Cantilevered Octagonal Helideck + Green Safety Beacons
        var hDeck = new THREE.Mesh(new THREE.CylinderGeometry(8.2, 8.2, 0.65, 8), new THREE.MeshStandardMaterial({ color: 0x0f766e, metalness: 0.35, roughness: 0.55 }));
        hDeck.position.set(11.5, 11.2, 0); g.add(hDeck);
        var hRing = new THREE.Mesh(new THREE.TorusGeometry(6.3, 0.22, 8, 32), M.safetyYellow);
        hRing.rotation.x = Math.PI / 2; hRing.position.set(11.5, 11.6, 0); g.add(hRing);
        var h1 = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.16, 4.4), M.white); h1.position.set(9.9, 11.62, 0); g.add(h1);
        var h2 = h1.clone(); h2.position.set(13.1, 11.62, 0); g.add(h2);
        var hc = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.16, 0.6), M.white); hc.position.set(11.5, 11.62, 0); g.add(hc);
        for (var b = 0; b < 8; b++) {
            var ba = b * (Math.PI / 4);
            var beacon = new THREE.Mesh(new THREE.SphereGeometry(0.24, 8, 8), new THREE.MeshBasicMaterial({ color: 0x39ff14 }));
            beacon.position.set(11.5 + Math.cos(ba) * 7.8, 11.7, Math.sin(ba) * 7.8); g.add(beacon);
        }

        // Detailed Procedural 3D Offshore Helicopter Parked on Helideck
        var heli = new THREE.Group();
        heli.position.set(11.5, 12.6, 0);
        var body = new THREE.Mesh(new THREE.BoxGeometry(4.4, 1.8, 2.0), new THREE.MeshStandardMaterial({ color: 0xe11d48, metalness: 0.4, roughness: 0.35 }));
        heli.add(body);
        var cockpit = new THREE.Mesh(new THREE.SphereGeometry(1.15, 14, 12), new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.8, roughness: 0.15 }));
        cockpit.position.set(2.1, -0.1, 0); heli.add(cockpit);
        var tail = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.48, 5.2, 10), M.white);
        tail.rotation.z = Math.PI / 2; tail.position.set(-4.4, 0.3, 0); heli.add(tail);
        var fin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.6, 0.18), new THREE.MeshStandardMaterial({ color: 0xe11d48 }));
        fin.position.set(-6.8, 0.9, 0); heli.add(fin);
        [-0.95, 0.95].forEach(function (sz) {
            var skid = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 4.4, 8), M.steelDark);
            skid.rotation.z = Math.PI / 2; skid.position.set(0.3, -1.0, sz); heli.add(skid);
        });
        var rotorHub = new THREE.Group();
        rotorHub.position.set(0.2, 1.3, 0);
        var bl1 = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.08, 0.32), M.steelDark); rotorHub.add(bl1);
        var bl2 = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.08, 9.2), M.steelDark); rotorHub.add(bl2);
        heli.add(rotorHub);
        g.add(heli);

        anims.push(function () {
            radarBar.rotation.y += 0.04;
            rotorHub.rotation.y += 0.09;
        });
        return { group: g, anims: anims, cam: { theta: 0.55, phi: 0.96, radius: 48, ty: 8 } };
    }

    // =========================================================================
    // INTERACTIVE 3D LUSH GREEN CRICKET STADIUM & BOWLER FIELD-SETTING ENGINE
    // =========================================================================
    var CRICKET_PRESETS = {
        powerplay: {
            title: 'Powerplay Pace Attack (2 Fielders Outside 30-Yard Circle)',
            desc: 'Aggressive new-ball field for fast bowlers: 2 Slips + Gully hunting outside edges, Ring fielders saving singles, and Fine Leg + Third Man guarding boundaries.',
            fielders: [
                [0, -10.5], [1.8, -11.5], [3.3, -10.8], [5.4, -8.5], [11.5, -2.5],
                [10.8, 5.5], [5.2, 11.2], [-5.2, 11.2], [-17.5, -13.5], [16.5, -14.5]
            ]
        },
        middle_spin: {
            title: 'Middle Overs Spin Control (4 Outside Circle)',
            desc: 'Squeeze run-rate against set batters: deep mid-wicket, long-on, long-off & deep square leg protect lofted hits while inner ring cuts off rotation.',
            fielders: [
                [0, -10.2], [2.2, -10.8], [10.5, -2.0], [9.5, 6.2], [5.8, 10.5],
                [-6.8, 8.8], [-19.5, 11.5], [-10.5, 20.5], [11.5, 20.0], [-20.5, -2.5]
            ]
        },
        death_yorker: {
            title: 'Death Overs Yorker Shield (5 Outside Circle)',
            desc: 'T20/ODI final overs strategy: 5 boundary riders covering Long-Off, Long-On, Deep Mid-Wicket, Deep Point & Fine Leg while bowler executes wide & straight yorkers.',
            fielders: [
                [0, -10.5], [6.8, -9.2], [11.5, 3.5], [-7.5, 8.5], [-19.8, -10.5],
                [21.0, -1.5], [11.5, 20.5], [-11.5, 20.5], [-20.5, 10.5], [18.5, 13.5]
            ]
        },
        test_offside: {
            title: 'Test Match Off-Side Corridor Trap (3 Slips + Gully)',
            desc: 'Classic red-ball discipline: packed slip cordon (3 Slips + Gully + Backward Point) challenging the batter outside off stump with zero easy cover drives.',
            fielders: [
                [0, -10.5], [1.7, -11.6], [3.1, -11.1], [4.4, -10.3], [6.4, -7.8],
                [10.2, -3.2], [12.0, 4.2], [6.2, 11.8], [-6.2, 11.5], [-14.5, -13.5]
            ]
        }
    };

    function buildCricketStadiumModel() {
        var g = new THREE.Group();
        var anims = [];

        // Lush Greenery Outer Park Ring + Stadium Bowl
        var outerGrass = new THREE.Mesh(new THREE.CylinderGeometry(42, 44, 0.8, 48), new THREE.MeshStandardMaterial({ color: 0x14532d, roughness: 0.9 }));
        outerGrass.position.y = -0.6; g.add(outerGrass);
        var field = new THREE.Mesh(new THREE.CylinderGeometry(28, 28, 0.4, 48), new THREE.MeshStandardMaterial({ map: makeGrassTexture('cricket'), roughness: 0.8 }));
        field.position.y = 0; g.add(field);

        // 22-Yard Clay Pitch + Crease Lines + Wooden Stumps & Bails
        var pitch = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.08, 17.5), new THREE.MeshStandardMaterial({ color: 0xd6b888, roughness: 0.85 }));
        pitch.position.y = 0.22; g.add(pitch);
        var stumpMat = new THREE.MeshStandardMaterial({ color: 0xfef3c7 });
        [-8.0, 8.0].forEach(function (sz) {
            [-0.25, 0, 0.25].forEach(function (sx) {
                var st = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.0, 8), stumpMat);
                st.position.set(sx, 0.72, sz); g.add(st);
            });
            var crease = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.03, 0.14), new THREE.MeshBasicMaterial({ color: 0xffffff }));
            crease.position.set(0, 0.27, sz + (sz < 0 ? 1.1 : -1.1)); g.add(crease);
        });

        // Curved Stadium Stands + 4 Tall Floodlight Towers
        var standLower = new THREE.Mesh(new THREE.TorusGeometry(32.5, 3.2, 8, 48), new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 }));
        standLower.rotation.x = Math.PI / 2; standLower.position.y = 2.4; g.add(standLower);
        var standRoof = new THREE.Mesh(new THREE.TorusGeometry(35.2, 1.1, 8, 48), new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.5, roughness: 0.4 }));
        standRoof.rotation.x = Math.PI / 2; standRoof.position.y = 6.2; g.add(standRoof);

        [[-25, -25], [25, -25], [-25, 25], [25, 25]].forEach(function (p) {
            var tower = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.85, 22, 10), new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.7 }));
            tower.position.set(p[0], 11, p[1]); g.add(tower);
            var head = new THREE.Mesh(new THREE.BoxGeometry(4.2, 2.2, 1.2), new THREE.MeshBasicMaterial({ color: 0xfefce8 }));
            head.position.set(p[0], 22, p[1]); head.lookAt(0, 2, 0); g.add(head);
        });

        // Batter (Amber) + Bowler (Cyan) + 10 Animated Tactical Fielders (Neon Green!)
        function makePlayer(color) {
            var p = new THREE.Group();
            var body = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.48, 1.5, 10), new THREE.MeshStandardMaterial({ color: color, roughness: 0.4 }));
            body.position.y = 0.95; p.add(body);
            var head = new THREE.Mesh(new THREE.SphereGeometry(0.36, 10, 10), new THREE.MeshStandardMaterial({ color: 0xfde68a }));
            head.position.y = 1.95; p.add(head);
            var ring = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.08, 6, 18), new THREE.MeshBasicMaterial({ color: color }));
            ring.rotation.x = Math.PI / 2; ring.position.y = 0.28; p.add(ring);
            return p;
        }
        var batter = makePlayer(0xf59e0b); batter.position.set(0.5, 0, -7.2); g.add(batter);
        var bowler = makePlayer(0x38bdf8); bowler.position.set(-0.6, 0, 10.5); g.add(bowler);

        var fielders = [];
        var fGoals = [];
        CRICKET_PRESETS.powerplay.fielders.forEach(function (pos) {
            var f = makePlayer(0x39ff14);
            f.position.set(pos[0], 0, pos[1]);
            g.add(f); fielders.push(f); fGoals.push([pos[0], pos[1]]);
        });

        // Animated Red Cricket Ball Bowling Arc
        var ball = new THREE.Mesh(new THREE.SphereGeometry(0.28, 10, 10), new THREE.MeshBasicMaterial({ color: 0xff3b3b }));
        g.add(ball);

        anims.push(function (t) {
            for (var i = 0; i < fielders.length; i++) {
                fielders[i].position.x += (fGoals[i][0] - fielders[i].position.x) * 0.09;
                fielders[i].position.z += (fGoals[i][1] - fielders[i].position.z) * 0.09;
            }
            var phase = (t * 0.7) % 1;
            ball.position.z = 9.5 - phase * 17.5;
            ball.position.x = -0.3 + phase * 0.65;
            ball.position.y = 0.45 + Math.abs(Math.sin(phase * Math.PI * 1.45)) * 2.1;
        });

        return {
            group: g, anims: anims, cam: { theta: 0.52, phi: 0.86, radius: 56, ty: 2 },
            setPreset: function (key) {
                var p = CRICKET_PRESETS[key];
                if (!p) return null;
                for (var i = 0; i < fGoals.length && i < p.fielders.length; i++) {
                    fGoals[i] = [p.fielders[i][0], p.fielders[i][1]];
                }
                return p;
            }
        };
    }

    // =========================================================================
    // INTERACTIVE 3D LUSH GREEN FOOTBALL STADIUM & TACTICAL FORMATION ENGINE
    // =========================================================================
    var FOOTBALL_PRESETS = {
        '433': {
            title: '4-3-3 High Press (Attacking Width)',
            desc: 'Modern European press: 4 defenders, a 3-man midfield triangle controlling the center, and wide wingers stretching the opposition full-backs.',
            home: [[0,-20],[-10,-12],[-3.5,-13],[3.5,-13],[10,-12],[-6,-4],[0,-6],[6,-4],[-10,6],[0,9],[10,6]]
        },
        '4231': {
            title: '4-2-3-1 Midfield Control (Double Pivot)',
            desc: 'Balanced championship system: two holding midfielders shield the back four while a #10 playmaker links the wingers and lone striker.',
            home: [[0,-20],[-10,-13],[-3.5,-14],[3.5,-14],[10,-13],[-4,-7],[4,-7],[-9,1],[0,2],[9,1],[0,10]]
        },
        '352': {
            title: '3-5-2 Wing-Back Overload',
            desc: 'Three center-backs release high-energy wing-backs down both touchlines while two strikers pin opposing center-backs.',
            home: [[0,-20],[-7,-13],[0,-14],[7,-13],[-12,-2],[-5,-5],[0,-7],[5,-5],[12,-2],[-4,8],[4,8]]
        },
        '442': {
            title: '4-4-2 Classic Compact Counter',
            desc: 'Two compact defensive banks of four deny central space before launching fast vertical counter-attacks to a twin strike partnership.',
            home: [[0,-20],[-10,-13],[-3.5,-14],[3.5,-14],[10,-13],[-10,-4],[-3.5,-5],[3.5,-5],[10,-4],[-4,7],[4,7]]
        }
    };

    function buildFootballStadiumModel() {
        var g = new THREE.Group();
        var anims = [];

        var surround = new THREE.Mesh(new THREE.BoxGeometry(46, 0.8, 62), new THREE.MeshStandardMaterial({ color: 0x14532d, roughness: 0.9 }));
        surround.position.y = -0.5; g.add(surround);
        var pitch = new THREE.Mesh(new THREE.BoxGeometry(34, 0.4, 50), new THREE.MeshStandardMaterial({ map: makeGrassTexture('football'), roughness: 0.8 }));
        g.add(pitch);

        // 3D White Goalposts & Nets at Both Ends
        var postMat = new THREE.MeshStandardMaterial({ color: 0xffffff });
        var netMat = new THREE.MeshBasicMaterial({ color: 0xe2e8f0, wireframe: true, transparent: true, opacity: 0.45 });
        [-22.5, 22.5].forEach(function (gz) {
            var sign = gz < 0 ? -1 : 1;
            [-3.4, 3.4].forEach(function (gx) {
                var post = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.6, 8), postMat);
                post.position.set(gx, 1.45, gz); g.add(post);
            });
            var bar = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 6.9, 8), postMat);
            bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.75, gz); g.add(bar);
            var net = new THREE.Mesh(new THREE.BoxGeometry(6.8, 2.5, 2.0), netMat);
            net.position.set(0, 1.45, gz + sign * 1.0); g.add(net);
        });

        // Stadium Stands + 4 Floodlight Towers
        var standMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.7 });
        [-21.5, 21.5].forEach(function (sx) {
            var side = new THREE.Mesh(new THREE.BoxGeometry(4.2, 6.5, 52), standMat);
            side.position.set(sx, 3.2, 0); g.add(side);
        });
        [[-22, -28], [22, -28], [-22, 28], [22, 28]].forEach(function (p) {
            var tw = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.75, 20, 10), new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.7 }));
            tw.position.set(p[0], 10, p[1]); g.add(tw);
            var fl = new THREE.Mesh(new THREE.BoxGeometry(3.8, 2.0, 1.0), new THREE.MeshBasicMaterial({ color: 0xfefce8 }));
            fl.position.set(p[0], 20, p[1]); fl.lookAt(0, 2, 0); g.add(fl);
        });

        function makeFootPlayer(color) {
            var p = new THREE.Group();
            var b = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.52, 1.6, 10), new THREE.MeshStandardMaterial({ color: color, roughness: 0.35 }));
            b.position.y = 0.95; p.add(b);
            var h = new THREE.Mesh(new THREE.SphereGeometry(0.38, 10, 10), new THREE.MeshStandardMaterial({ color: 0xfef3c7 }));
            h.position.y = 2.0; p.add(h);
            return p;
        }

        var homePlayers = [], homeGoals = [];
        FOOTBALL_PRESETS['433'].home.forEach(function (pos) {
            var pl = makeFootPlayer(0x39ff14);
            pl.position.set(pos[0], 0, pos[1]);
            g.add(pl); homePlayers.push(pl); homeGoals.push([pos[0], pos[1]]);
        });
        // Away XI (Sky Blue)
        [[0,20],[-9,12],[-3,13],[3,13],[9,12],[-7,4],[0,5],[7,4],[-8,-3],[0,-5],[8,-3]].forEach(function (pos) {
            var pl = makeFootPlayer(0x38bdf8);
            pl.position.set(pos[0], 0, pos[1]); g.add(pl);
        });

        var ball = new THREE.Mesh(new THREE.SphereGeometry(0.45, 12, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }));
        ball.position.y = 0.65; g.add(ball);

        anims.push(function (t) {
            for (var i = 0; i < homePlayers.length; i++) {
                homePlayers[i].position.x += (homeGoals[i][0] - homePlayers[i].position.x) * 0.085;
                homePlayers[i].position.z += (homeGoals[i][1] - homePlayers[i].position.z) * 0.085;
            }
            ball.position.x = Math.sin(t * 1.1) * 9.5;
            ball.position.z = Math.cos(t * 0.7) * 8.5;
        });

        return {
            group: g, anims: anims, cam: { theta: 0.68, phi: 0.88, radius: 58, ty: 2 },
            setFormation: function (key) {
                var p = FOOTBALL_PRESETS[key];
                if (!p) return null;
                for (var i = 0; i < homeGoals.length && i < p.home.length; i++) {
                    homeGoals[i] = [p.home[i][0], p.home[i][1]];
                }
                return p;
            }
        };
    }

    // =========================================================================
    // MOUNT CONTROLLERS PER PAGE
    // =========================================================================
    var activeSkySyncers = [];
    api.syncSiteTheme = function (siteMode) {
        var sky = siteMode === 'day' ? 'day' : 'night';
        activeSkySyncers.forEach(function (fn) { fn(sky); });
    };

    function boot3D() {
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        if (typeof THREE === 'undefined') { setTimeout(boot3D, 200); return; }

        var initialSky = document.documentElement.classList.contains('zenith-day') ? 'day' : 'night';

        // 1. DEDICATED /energy 5-MODEL OIL & GAS LAB
        var ogCv = document.getElementById('oil-gas-plant-canvas');
        if (ogCv) {
            var ogShell = document.getElementById('plant-3d-container');
            var ogStage = createOrbitStage(ogCv, { theta: 0.7, phi: 1.0, radius: 60, ty: 4, defaultSky: initialSky });
            ogStage.applySky(initialSky, ogShell);
            var M = oilGasMats();
            var unitMeta = {
                full_plant: { builder: buildFullPlantModel, title: '1. Full Offshore FPSO / FLNG Facility', desc: 'Complete offshore vessel hull with dark non-slip steel deck, bow turret mooring, topside process modules, Moss LNG domes, aft living quarters, helideck & angled flare boom over ocean waves.' },
                distillation: { builder: buildDistillationModel, title: '2. Fractional Distillation Tower & Lattice Flare Derrick', desc: 'Dedicated multi-tray fractionation column with thermal gradient bands (hot crude base to cool overhead vapor), reboiler, reflux condenser drum, and 4-leg derrick flare stack with animated thermal plume.' },
                lng: { builder: buildLngTankModel, title: '3. Cryogenic LNG Storage Tank & Liquefaction Cold Box', desc: 'Dedicated full-containment double-wall cylindrical LNG tank (-162°C) with spiral stairway, Main Cryogenic Heat Exchanger (MCHE) cold box, BOG compressor skid & marine loading arms.' },
                separator: { builder: buildSeparatorModel, title: '4. Cutaway 3-Phase Separator & Multi-Tier Pipe Rack', desc: 'Dedicated horizontal 3-phase separator with cutaway viewport showing Blue Produced Water, Amber Crude Oil spilling over the internal Weir Plate, Cyan Gas through the Demister Pad & 2-tier pipe rack.' },
                control: { builder: buildControlHelideckModel, title: '5. Offshore SCADA Control Complex, Crane & Helideck', desc: 'Dedicated multi-deck offshore accommodation & SCADA control center with spinning radar scanner, pedestal crane, cantilevered octagonal helideck & idling 3D offshore helicopter.' }
            };
            var currentUnit = null;
            function loadOilUnit(key) {
                var spec = unitMeta[key] || unitMeta.full_plant;
                if (currentUnit) ogStage.scene.remove(currentUnit.group);
                currentUnit = spec.builder(M);
                ogStage.scene.add(currentUnit.group);
                ogStage.goal.theta = currentUnit.cam.theta;
                ogStage.goal.phi = currentUnit.cam.phi;
                ogStage.goal.radius = currentUnit.cam.radius;
                ogStage.goal.ty = currentUnit.cam.ty;
                var tEl = document.getElementById('plant-unit-title');
                var dEl = document.getElementById('plant-unit-desc');
                if (tEl) tEl.textContent = spec.title;
                if (dEl) dEl.textContent = spec.desc;
            }
            loadOilUnit('full_plant');

            window.setPlantView = function (key, btn) {
                document.querySelectorAll('#plant-3d-container .plant-hud-controls .plant-preset-btn').forEach(function (b) { b.classList.remove('active'); });
                if (btn) btn.classList.add('active');
                loadOilUnit(key);
            };
            window.togglePlantSpin = function () {
                ogStage.state.autoSpin = !ogStage.state.autoSpin;
                var sb = document.getElementById('plant-spin-btn');
                if (sb) sb.classList.toggle('active', ogStage.state.autoSpin);
            };
            window.cyclePlantSky = function (btn) {
                var next = ogStage.state.sky === 'night' ? 'day' : (ogStage.state.sky === 'day' ? 'sunset' : 'night');
                ogStage.applySky(next, ogShell);
                if (btn) btn.innerHTML = next === 'day' ? '<i class="fas fa-sun"></i> Day' : (next === 'sunset' ? '<i class="fas fa-cloud-sun"></i> Sunset' : '<i class="fas fa-moon"></i> Night');
            };
            activeSkySyncers.push(function (s) { ogStage.applySky(s, ogShell); });

            var ogVis = true;
            new IntersectionObserver(function (e) { ogVis = e[0].isIntersecting; }, { threshold: 0.02 }).observe(ogCv);
            var ogClock = new THREE.Clock();
            (function loopOg() {
                requestAnimationFrame(loopOg);
                if (!ogVis || document.hidden) return;
                var t = ogClock.getElapsedTime();
                ogStage.updateCamera();
                if (currentUnit) currentUnit.anims.forEach(function (fn) { fn(t); });
                ogStage.renderer.render(ogStage.scene, ogStage.camera);
            })();
        }

        // 2. DEDICATED /cricket 3D LUSH GREEN CRICKET STADIUM & FIELD-SETTING LAB
        var crCv = document.getElementById('cricket-3d-canvas');
        if (crCv) {
            var crShell = document.getElementById('cricket-3d-container');
            var crStage = createOrbitStage(crCv, { theta: 0.52, phi: 0.86, radius: 56, ty: 2, defaultSky: initialSky });
            crStage.applySky(initialSky, crShell);
            var crModel = buildCricketStadiumModel();
            crStage.scene.add(crModel.group);

            window.setCricketField = function (key, btn) {
                document.querySelectorAll('#cricket-3d-container .plant-hud-controls .plant-preset-btn').forEach(function (b) { b.classList.remove('active'); });
                if (btn) btn.classList.add('active');
                var p = crModel.setPreset(key);
                if (p) {
                    var tEl = document.getElementById('cr3d-title');
                    var dEl = document.getElementById('cr3d-desc');
                    if (tEl) tEl.textContent = p.title;
                    if (dEl) dEl.textContent = p.desc;
                }
            };
            window.toggleCricketSky = function (btn) {
                var next = crStage.state.sky === 'night' ? 'day' : 'night';
                crStage.applySky(next, crShell);
                if (btn) btn.innerHTML = next === 'day' ? '<i class="fas fa-sun"></i> Day Match' : '<i class="fas fa-moon"></i> Floodlights';
            };
            activeSkySyncers.push(function (s) { crStage.applySky(s, crShell); });

            var crVis = true;
            new IntersectionObserver(function (e) { crVis = e[0].isIntersecting; }, { threshold: 0.02 }).observe(crCv);
            var crClock = new THREE.Clock();
            (function loopCr() {
                requestAnimationFrame(loopCr);
                if (!crVis || document.hidden) return;
                var t = crClock.getElapsedTime();
                crStage.updateCamera();
                crModel.anims.forEach(function (fn) { fn(t); });
                crStage.renderer.render(crStage.scene, crStage.camera);
            })();
        }

        // 3. DEDICATED /football 3D LUSH GREEN FOOTBALL STADIUM & FORMATION LAB
        var fbCv = document.getElementById('football-3d-canvas');
        if (fbCv) {
            var fbShell = document.getElementById('football-3d-container');
            var fbStage = createOrbitStage(fbCv, { theta: 0.68, phi: 0.88, radius: 58, ty: 2, defaultSky: initialSky });
            fbStage.applySky(initialSky, fbShell);
            var fbModel = buildFootballStadiumModel();
            fbStage.scene.add(fbModel.group);

            window.setFootballFormation = function (key, btn) {
                document.querySelectorAll('#football-3d-container .plant-hud-controls .plant-preset-btn').forEach(function (b) { b.classList.remove('active'); });
                if (btn) btn.classList.add('active');
                var p = fbModel.setFormation(key);
                if (p) {
                    var tEl = document.getElementById('fb3d-title');
                    var dEl = document.getElementById('fb3d-desc');
                    if (tEl) tEl.textContent = p.title;
                    if (dEl) dEl.textContent = p.desc;
                }
            };
            window.toggleFootballSky = function (btn) {
                var next = fbStage.state.sky === 'night' ? 'day' : 'night';
                fbStage.applySky(next, fbShell);
                if (btn) btn.innerHTML = next === 'day' ? '<i class="fas fa-sun"></i> Daylight' : '<i class="fas fa-moon"></i> Floodlights';
            };
            activeSkySyncers.push(function (s) { fbStage.applySky(s, fbShell); });

            var fbVis = true;
            new IntersectionObserver(function (e) { fbVis = e[0].isIntersecting; }, { threshold: 0.02 }).observe(fbCv);
            var fbClock = new THREE.Clock();
            (function loopFb() {
                requestAnimationFrame(loopFb);
                if (!fbVis || document.hidden) return;
                var t = fbClock.getElapsedTime();
                fbStage.updateCamera();
                fbModel.anims.forEach(function (fn) { fn(t); });
                fbStage.renderer.render(fbStage.scene, fbStage.camera);
            })();
        }

        // 4. HOMEPAGE (/) 3-IN-1 INTERACTIVE 3D SHOWCASE SWITCHER (1 SINGLE WEBGL CONTEXT!)
        var hmCv = document.getElementById('home-3d-canvas');
        if (hmCv) {
            var hmShell = document.getElementById('home-3d-container');
            var hmStage = createOrbitStage(hmCv, { theta: 0.65, phi: 0.96, radius: 58, ty: 4, defaultSky: initialSky });
            hmStage.applySky(initialSky, hmShell);
            var Mh = oilGasMats();
            var hmCurrent = null;
            var hmMeta = {
                oil: { title: '3D Offshore FPSO / FLNG Facility', desc: 'Explore 5 completely distinct 3D Oil & Gas models (Full Plant, Distillation Tower, Cryogenic LNG Tank, Cutaway 3-Phase Separator & Control/Helideck) on our Engineering Hub.', link: '/energy', linkText: 'Open All 5 Oil & Gas 3D Units →' },
                cricket: { title: '3D Cricket Stadium & Bowler Field-Setting', desc: 'Lush green 3D stadium with live bowler field presets (Powerplay, Spin Control, Death Yorkers, Test Off-Side Trap) — previewing our upcoming Google Play Cricket Strategy App!', link: '/cricket', linkText: 'Open Full Cricket 3D Lab →' },
                football: { title: '3D Football Pitch & Tactical Formations', desc: 'Lush striped European stadium with animated 11-vs-11 formations (4-3-3, 4-2-3-1, 3-5-2, 4-4-2) and Day/Night floodlights.', link: '/football', linkText: 'Open Full Football 3D Lab →' }
            };
            function loadHome3D(which) {
                if (hmCurrent) hmStage.scene.remove(hmCurrent.group);
                if (which === 'cricket') hmCurrent = buildCricketStadiumModel();
                else if (which === 'football') hmCurrent = buildFootballStadiumModel();
                else hmCurrent = buildFullPlantModel(Mh);
                hmStage.scene.add(hmCurrent.group);
                hmStage.goal.theta = hmCurrent.cam.theta;
                hmStage.goal.phi = hmCurrent.cam.phi;
                hmStage.goal.radius = hmCurrent.cam.radius;
                hmStage.goal.ty = hmCurrent.cam.ty;
                var info = hmMeta[which] || hmMeta.oil;
                var tEl = document.getElementById('hm3d-title');
                var dEl = document.getElementById('hm3d-desc');
                var aEl = document.getElementById('hm3d-link');
                if (tEl) tEl.textContent = info.title;
                if (dEl) dEl.textContent = info.desc;
                if (aEl) { aEl.href = info.link; aEl.textContent = info.linkText; }
            }
            loadHome3D('oil');

            window.switchHome3D = function (which, btn) {
                document.querySelectorAll('#home-3d-container .plant-hud-controls .plant-preset-btn').forEach(function (b) { b.classList.remove('active'); });
                if (btn) btn.classList.add('active');
                loadHome3D(which);
            };
            window.toggleHomeSky = function (btn) {
                var next = hmStage.state.sky === 'night' ? 'day' : (hmStage.state.sky === 'day' ? 'sunset' : 'night');
                hmStage.applySky(next, hmShell);
                if (btn) btn.innerHTML = next === 'day' ? '<i class="fas fa-sun"></i> Day' : (next === 'sunset' ? '<i class="fas fa-cloud-sun"></i> Sunset' : '<i class="fas fa-moon"></i> Night');
            };
            activeSkySyncers.push(function (s) { hmStage.applySky(s, hmShell); });

            var hmVis = true;
            new IntersectionObserver(function (e) { hmVis = e[0].isIntersecting; }, { threshold: 0.02 }).observe(hmCv);
            var hmClock = new THREE.Clock();
            (function loopHm() {
                requestAnimationFrame(loopHm);
                if (!hmVis || document.hidden) return;
                var t = hmClock.getElapsedTime();
                hmStage.updateCamera();
                if (hmCurrent) hmCurrent.anims.forEach(function (fn) { fn(t); });
                hmStage.renderer.render(hmStage.scene, hmStage.camera);
            })();
        }
    }

    window.addEventListener('DOMContentLoaded', boot3D);
})();
