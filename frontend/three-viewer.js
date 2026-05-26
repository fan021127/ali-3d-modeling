class ThreeViewer {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.model = null;
        this.wireframeModel = null;
        this.rotationSpeed = 0.3;
        this.wireframe = false;
        this.color = '#00d4ff';
        this.animationId = null;
        this.mouseDown = false;
        this.rightDown = false;
        this.lastMouseX = 0;
        this.lastMouseY = 0;
        this.rotationX = 0.3;
        this.rotationY = 0;
        this.targetRotX = 0.3;
        this.targetRotY = 0;
        this.panX = 0;
        this.panY = 0;
        this.ambientLight = null;
        this.dirLight = null;
        this.fillLight = null;
        this.rimLight = null;

        this.init();
    }

    init() {
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x080c14);
        this.scene.fog = new THREE.FogExp2(0x080c14, 0.08);

        const w = this.container.clientWidth || 600;
        const h = this.container.clientHeight || 500;

        this.camera = new THREE.PerspectiveCamera(40, w / h, 0.01, 100);
        this.camera.position.set(3, 2.5, 4);
        this.camera.lookAt(0, 0, 0);

        this.renderer = new THREE.WebGLRenderer({
            antialias: true,
            alpha: false,
            powerPreference: 'high-performance'
        });
        this.renderer.setSize(w, h);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
        this.renderer.toneMappingExposure = 1.2;
        this.renderer.outputEncoding = THREE.sRGBEncoding;
        this.container.appendChild(this.renderer.domElement);

        this.ambientLight = new THREE.AmbientLight(0x4488aa, 0.4);
        this.scene.add(this.ambientLight);

        this.dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
        this.dirLight.position.set(5, 8, 5);
        this.dirLight.castShadow = true;
        this.dirLight.shadow.mapSize.width = 1024;
        this.dirLight.shadow.mapSize.height = 1024;
        this.dirLight.shadow.camera.near = 0.1;
        this.dirLight.shadow.camera.far = 50;
        this.dirLight.shadow.camera.left = -5;
        this.dirLight.shadow.camera.right = 5;
        this.dirLight.shadow.camera.top = 5;
        this.dirLight.shadow.camera.bottom = -5;
        this.dirLight.shadow.bias = -0.001;
        this.scene.add(this.dirLight);

        this.fillLight = new THREE.DirectionalLight(0x00d4ff, 0.3);
        this.fillLight.position.set(-4, 2, -3);
        this.scene.add(this.fillLight);

        this.rimLight = new THREE.DirectionalLight(0x7c3aed, 0.25);
        this.rimLight.position.set(0, -2, -5);
        this.scene.add(this.rimLight);

        const hemiLight = new THREE.HemisphereLight(0x00d4ff, 0x080c14, 0.2);
        this.scene.add(hemiLight);

        this.setupGrid();
        this.setupGround();
        this.setupControls();
        this.animate();

        window.addEventListener('resize', () => this.resize());
    }

    setupGrid() {
        const gridGroup = new THREE.Group();

        const gridSize = 6;
        const gridDivisions = 30;
        const gridHelper = new THREE.GridHelper(gridSize, gridDivisions, 0x1a2a40, 0x0d1520);
        gridHelper.position.y = -1.5;
        gridHelper.material.opacity = 0.4;
        gridHelper.material.transparent = true;
        gridGroup.add(gridHelper);

        const centerLineX = new THREE.GridHelper(gridSize, 1, 0x00d4ff, 0x00d4ff);
        centerLineX.position.y = -1.49;
        centerLineX.material.opacity = 0.15;
        centerLineX.material.transparent = true;
        gridGroup.add(centerLineX);

        const centerLineZ = new THREE.GridHelper(gridSize, 1, 0x00d4ff, 0x00d4ff);
        centerLineZ.position.y = -1.49;
        centerLineZ.rotation.y = Math.PI / 2;
        centerLineZ.material.opacity = 0.15;
        centerLineZ.material.transparent = true;
        gridGroup.add(centerLineZ);

        this.scene.add(gridGroup);
    }

    setupGround() {
        const groundGeo = new THREE.PlaneGeometry(20, 20);
        const groundMat = new THREE.ShadowMaterial({ opacity: 0.15 });
        const ground = new THREE.Mesh(groundGeo, groundMat);
        ground.rotation.x = -Math.PI / 2;
        ground.position.y = -1.5;
        ground.receiveShadow = true;
        this.scene.add(ground);
    }

    setupControls() {
        const canvas = this.renderer.domElement;

        canvas.addEventListener('mousedown', (e) => {
            if (e.button === 0) {
                this.mouseDown = true;
            } else if (e.button === 2) {
                this.rightDown = true;
            }
            this.lastMouseX = e.clientX;
            this.lastMouseY = e.clientY;
        });

        canvas.addEventListener('mousemove', (e) => {
            const dx = e.clientX - this.lastMouseX;
            const dy = e.clientY - this.lastMouseY;

            if (this.mouseDown) {
                this.targetRotY += dx * 0.008;
                this.targetRotX += dy * 0.008;
                this.targetRotX = Math.max(-Math.PI / 2, Math.min(Math.PI / 2, this.targetRotX));
            }

            if (this.rightDown) {
                this.panX += dx * 0.003;
                this.panY -= dy * 0.003;
            }

            this.lastMouseX = e.clientX;
            this.lastMouseY = e.clientY;
        });

        canvas.addEventListener('mouseup', () => {
            this.mouseDown = false;
            this.rightDown = false;
        });

        canvas.addEventListener('mouseleave', () => {
            this.mouseDown = false;
            this.rightDown = false;
        });

        canvas.addEventListener('contextmenu', (e) => e.preventDefault());

        canvas.addEventListener('wheel', (e) => {
            e.preventDefault();
            const zoomSpeed = 0.002;
            this.camera.position.z += e.deltaY * zoomSpeed;
            this.camera.position.x += e.deltaY * zoomSpeed * 0.5;
            this.camera.position.y += e.deltaY * zoomSpeed * 0.3;
            const dist = this.camera.position.length();
            if (dist < 1.5) {
                this.camera.position.normalize().multiplyScalar(1.5);
            }
            if (dist > 20) {
                this.camera.position.normalize().multiplyScalar(20);
            }
        }, { passive: false });
    }

    loadModel(vertices, faces, normals) {
        if (this.model) {
            this.scene.remove(this.model);
            this.model.geometry.dispose();
            this.model.material.dispose();
        }
        if (this.wireframeModel) {
            this.scene.remove(this.wireframeModel);
            this.wireframeModel.geometry.dispose();
            this.wireframeModel.material.dispose();
            this.wireframeModel = null;
        }

        const smoothNormals = this._smoothNormals(vertices, faces);

        const geometry = new THREE.BufferGeometry();
        const posArray = new Float32Array(faces.length * 9);
        const normArray = new Float32Array(faces.length * 9);

        for (let i = 0; i < faces.length; i++) {
            const face = faces[i];
            for (let j = 0; j < 3; j++) {
                const vi = face[j];
                posArray[i * 9 + j * 3 + 0] = vertices[vi][0];
                posArray[i * 9 + j * 3 + 1] = vertices[vi][1];
                posArray[i * 9 + j * 3 + 2] = vertices[vi][2];
                if (smoothNormals[vi]) {
                    normArray[i * 9 + j * 3 + 0] = smoothNormals[vi][0];
                    normArray[i * 9 + j * 3 + 1] = smoothNormals[vi][1];
                    normArray[i * 9 + j * 3 + 2] = smoothNormals[vi][2];
                }
            }
        }

        geometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
        geometry.setAttribute('normal', new THREE.BufferAttribute(normArray, 3));

        const material = new THREE.MeshPhysicalMaterial({
            color: new THREE.Color(this.color),
            metalness: 0.15,
            roughness: 0.35,
            clearcoat: 0.4,
            clearcoatRoughness: 0.2,
            reflectivity: 0.5,
            envMapIntensity: 0.8,
            flatShading: false,
            side: THREE.DoubleSide,
            wireframe: false
        });

        this.model = new THREE.Mesh(geometry, material);
        this.model.castShadow = true;
        this.model.receiveShadow = true;

        geometry.computeBoundingBox();
        const box = geometry.boundingBox;
        const center = new THREE.Vector3();
        box.getCenter(center);
        this.model.position.sub(center);

        const size = new THREE.Vector3();
        box.getSize(size);
        const maxDim = Math.max(size.x, size.y, size.z);
        const scale = 2 / maxDim;
        this.model.scale.set(scale, scale, scale);

        this.scene.add(this.model);

        const wireGeo = geometry.clone();
        const wireMat = new THREE.MeshBasicMaterial({
            color: new THREE.Color(this.color),
            wireframe: true,
            transparent: true,
            opacity: 0.15
        });
        this.wireframeModel = new THREE.Mesh(wireGeo, wireMat);
        this.wireframeModel.position.copy(this.model.position);
        this.wireframeModel.scale.copy(this.model.scale);
        this.wireframeModel.visible = this.wireframe;
        this.scene.add(this.wireframeModel);

        this._autoFrame();
        this.targetRotX = 0.3;
        this.targetRotY = 0;
        this.rotationX = 0.3;
        this.rotationY = 0;
    }

    _smoothNormals(vertices, faces) {
        const normals = new Array(vertices.length);
        for (let i = 0; i < vertices.length; i++) {
            normals[i] = [0, 0, 0];
        }

        for (const face of faces) {
            const v0 = vertices[face[0]];
            const v1 = vertices[face[1]];
            const v2 = vertices[face[2]];
            const ax = v1[0] - v0[0], ay = v1[1] - v0[1], az = v1[2] - v0[2];
            const bx = v2[0] - v0[0], by = v2[1] - v0[1], bz = v2[2] - v0[2];
            let nx = ay * bz - az * by;
            let ny = az * bx - ax * bz;
            let nz = ax * by - ay * bx;
            const len = Math.sqrt(nx * nx + ny * ny + nz * nz);
            if (len > 0) { nx /= len; ny /= len; nz /= len; }

            for (const vi of face) {
                normals[vi][0] += nx;
                normals[vi][1] += ny;
                normals[vi][2] += nz;
            }
        }

        for (let i = 0; i < normals.length; i++) {
            const n = normals[i];
            const len = Math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
            if (len > 0) {
                normals[i] = [n[0] / len, n[1] / len, n[2] / len];
            }
        }
        return normals;
    }

    _autoFrame() {
        if (!this.model) return;
        const box = new THREE.Box3().setFromObject(this.model);
        const size = new THREE.Vector3();
        const center = new THREE.Vector3();
        box.getSize(size);
        box.getCenter(center);
        const maxDim = Math.max(size.x, size.y, size.z);
        const dist = maxDim * 2.2;
        this.camera.position.set(dist * 0.7, dist * 0.5, dist);
        this.camera.lookAt(center);
    }

    animate() {
        this.animationId = requestAnimationFrame(() => this.animate());

        if (this.model) {
            if (!this.mouseDown) {
                this.targetRotY += this.rotationSpeed * 0.005;
            }

            this.rotationX += (this.targetRotX - this.rotationX) * 0.08;
            this.rotationY += (this.targetRotY - this.rotationY) * 0.08;

            this.model.rotation.x = this.rotationX;
            this.model.rotation.y = this.rotationY;
            this.model.position.x = this.panX;
            this.model.position.y = this.panY;

            if (this.wireframeModel) {
                this.wireframeModel.rotation.copy(this.model.rotation);
                this.wireframeModel.position.copy(this.model.position);
            }
        }

        this.renderer.render(this.scene, this.camera);
    }

    setRotationSpeed(speed) {
        this.rotationSpeed = speed;
    }

    setWireframe(enabled) {
        this.wireframe = enabled;
        if (this.wireframeModel) {
            this.wireframeModel.visible = enabled;
        }
        if (this.model) {
            this.model.material.wireframe = false;
        }
    }

    setColor(color) {
        this.color = color;
        if (this.model) {
            this.model.material.color.set(color);
        }
        if (this.wireframeModel) {
            this.wireframeModel.material.color.set(color);
        }
        if (this.fillLight) {
            this.fillLight.color.set(color);
        }
    }

    setLightIntensity(value) {
        if (this.ambientLight) this.ambientLight.intensity = 0.2 + value * 0.6;
        if (this.dirLight) this.dirLight.intensity = 0.4 + value * 0.8;
    }

    resize() {
        const w = this.container.clientWidth || 600;
        const h = this.container.clientHeight || 500;
        this.camera.aspect = w / h;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(w, h);
    }

    clearScene() {
        if (this.model) {
            this.scene.remove(this.model);
            this.model.geometry.dispose();
            this.model.material.dispose();
            this.model = null;
        }
        if (this.wireframeModel) {
            this.scene.remove(this.wireframeModel);
            this.wireframeModel.geometry.dispose();
            this.wireframeModel.material.dispose();
            this.wireframeModel = null;
        }
        this.panX = 0;
        this.panY = 0;
    }

    dispose() {
        if (this.animationId) cancelAnimationFrame(this.animationId);
        if (this.model) {
            this.model.geometry.dispose();
            this.model.material.dispose();
        }
        if (this.wireframeModel) {
            this.wireframeModel.geometry.dispose();
            this.wireframeModel.material.dispose();
        }
        this.renderer.dispose();
    }
}