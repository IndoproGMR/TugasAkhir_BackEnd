const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
canvas.width = window.innerWidth - 420;
//canvas.height = window.innerHeight - 20;
canvas.height = window.innerHeight - 10;

console.log(canvas.width)
console.log(canvas.height)

let nodes = {
  'start': { id: 'start', name: '$$START$$', x: 100, y: 100, connections: [] },
  'end': { id: 'end', name: '$$END$$', x: 700, y: 100, connections: [] }
};

let selectedNodeId = null;
let connectingNode = null;
let currentMouseX = 0, currentMouseY = 0;

let isDragging = false;
let dragOffsetX = 0;
let dragOffsetY = 0;

let selectedConnection = null;
//let isEditingConnection = false;

function drawNode(node) {
  ctx.fillStyle = node.name === '$$START$$' ? '#90EE90' : 
    node.name === '$$END$$' ? '#FFB6C1' : '#87CEEB';
  ctx.fillRect(node.x, node.y, 100, 50);
  ctx.strokeRect(node.x, node.y, 100, 50);

  // Draw connectors
  ctx.fillStyle = '#000';
  ctx.beginPath();
  ctx.arc(node.x + 50, node.y + 60, 5, 0, Math.PI * 2);
  ctx.arc(node.x + 50, node.y - 10, 5, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#000';
  ctx.font = '14px Arial';
  ctx.textAlign = 'center';
  ctx.fillText(node.name, node.x + 50, node.y + 30);
}

function drawConnection(source, target) {
  ctx.beginPath();
  ctx.moveTo(source.x + 50, source.y + 60);
  ctx.lineTo(target.x + 50, target.y - 10);
  ctx.strokeStyle = '#000';
  ctx.stroke();
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Draw connections
  Object.values(nodes).forEach(node => {
    node.connections.forEach((targetId, index) => {
      const target = nodes[targetId];
      if (target) {
        ctx.strokeStyle = selectedConnection?.source === node.id && 
          selectedConnection?.index === index ? '#ff0000' : '#000';
        ctx.lineWidth = selectedConnection?.source === node.id && 
          selectedConnection?.index === index ? 3 : 1;
        drawConnection(node, target);
      }
    });
  });

  // Draw nodes
  Object.values(nodes).forEach(drawNode);

  // Draw temporary connection
  if (connectingNode) {
    ctx.beginPath();
    ctx.moveTo(connectingNode.x + 50, connectingNode.y + 60);
    ctx.lineTo(currentMouseX, currentMouseY);
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 1;
    ctx.stroke();
  }
}

canvas.addEventListener('mousedown', (e) => {
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;

  // Reset selection
  selectedConnection = null;
  connectingNode = null;
  isDragging = false;

  // 1. Cek klik pada koneksi yang ada
  Object.values(nodes).forEach(node => {
    node.connections.forEach((targetId, index) => {
      const target = nodes[targetId];
      if (target && pointToLineDistance(x, y, 
        node.x + 50, node.y + 60, 
        target.x + 50, target.y - 10) < 5) {
        selectedConnection = { source: node.id, index: index };
      }
    });
  });

  // 2. Cek klik pada output connector
  if (!selectedConnection) {
    Object.values(nodes).forEach(node => {
      const outputX = node.x + 50;
      const outputY = node.y + 60;
      if (Math.hypot(x - outputX, y - outputY) < 10) {
        connectingNode = node;
      }
    });
  }

  // 3. Cek klik pada node untuk drag
  if (!selectedConnection && !connectingNode) {
    Object.values(nodes).forEach(node => {
      if (x > node.x && x < node.x + 100 && 
        y > node.y && y < node.y + 50) {
        selectedNodeId = node.id;
        isDragging = true;
        dragOffsetX = x - node.x;
        dragOffsetY = y - node.y;
      }
    });
  }
});


canvas.addEventListener('mousemove', (e) => {
  const rect = canvas.getBoundingClientRect();
  currentMouseX = e.clientX - rect.left;
  currentMouseY = e.clientY - rect.top;

  if (isDragging && selectedNodeId) {
    const node = nodes[selectedNodeId];
    node.x = currentMouseX - dragOffsetX;
    node.y = currentMouseY - dragOffsetY;
    draw();
    updateJSONPreview();
  }

  if (connectingNode) draw();
});



canvas.addEventListener('mouseup', (e) => {
  isDragging = false;

  if (connectingNode) {
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // Cari semua node yang dihover
    Object.values(nodes).forEach(node => {
      if (node !== connectingNode && 
        x > node.x && x < node.x + 100 && 
        y > node.y && y < node.y + 50) {

        // Tambahkan koneksi baru jika belum ada
        if (!connectingNode.connections.includes(node.id)) {
          connectingNode.connections.push(node.id);
        }
      }
    });

    connectingNode = null;
    updateJSONPreview();
    draw();
  }

  selectedConnection = null;
});


// Fungsi bantu untuk hitung jarak titik ke garis
function pointToLineDistance(px, py, x1, y1, x2, y2) {
  const A = px - x1;
  const B = py - y1;
  const C = x2 - x1;
  const D = y2 - y1;

  const dot = A * C + B * D;
  const lenSq = C * C + D * D;
  let param = -1;

  if (lenSq !== 0) {
    param = dot / lenSq;
  }

  let xx, yy;
  if (param < 0) {
    xx = x1;
    yy = y1;
  } else if (param > 1) {
    xx = x2;
    yy = y2;
  } else {
    xx = x1 + param * C;
    yy = y1 + param * D;
  }

  const dx = px - xx;
  const dy = py - yy;
  return Math.sqrt(dx * dx + dy * dy);
}

canvas.addEventListener('mouseleave', () => {
  isDragging = false;
  connectingNode = null;
});

canvas.addEventListener('dblclick', (e) => {
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;

  const node = Object.values(nodes).find(n => 
    x > n.x && x < n.x + 100 && 
    y > n.y && y < n.y + 50
  );

  if (node) {
    const newName = prompt('Rename node:', node.name);
    if (newName && isNameUnique(newName, node.id)) {
      node.name = newName;
      updateJSONPreview();
      draw();
    }
  } else {
    const name = prompt('Node name:');
    if (name && isNameUnique(name)) {
      addNode(name, x - 50, y - 25);
      updateJSONPreview();
      draw();
    }
  }
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Delete') {
    // Hapus koneksi terpilih
    if (selectedConnection) {
      const sourceNode = nodes[selectedConnection.source];
      sourceNode.connections.splice(selectedConnection.index, 1);
      updateJSONPreview();
      draw();
    }
    // Hapus node terpilih
    else if (selectedNodeId) {
      if (nodes[selectedNodeId].name === '$$START$$' || 
        nodes[selectedNodeId].name === '$$END$$') return;

      delete nodes[selectedNodeId];
      Object.values(nodes).forEach(n => {
        n.connections = n.connections.filter(id => id !== selectedNodeId);
      });
      selectedNodeId = null;
      updateJSONPreview();
      draw();
    }
  }
});

function isNameUnique(name, excludeId = null) {
  return !Object.values(nodes).some(n => 
    n.name === name && 
    n.id !== excludeId &&
    n.name !== '$$START$$' && 
    n.name !== '$$END$$'
  );
}

function addNode(name, x, y) {
  const id = 'node_' + Date.now();
  nodes[id] = { id, name, x, y, connections: [] };
}

function generateCompiledJSON() {
  const compiled = {
    '$$LIMITWORD$$': parseInt(document.getElementById('limitWord').value) || 5,
    '$$START$$': [],
    '$$END$$': []
  };

  Object.values(nodes).forEach(node => {
    if (node.name === '$$START$$') {
      compiled['$$START$$'] = node.connections.map(id => nodes[id].name);
    } else if (node.name !== '$$END$$') {
      compiled[node.name] = node.connections.map(id => nodes[id].name);
    }
  });

  return compiled;
}

function updateJSONPreview() {
  document.getElementById('jsonPreview').value = 
    JSON.stringify(generateCompiledJSON(), null, 2);
}

function saveConfig() {
  const category = document.getElementById('categorySelect').value;
  if (!category) {
    alert('Pilih kategori terlebih dahulu!');
    return;
  }

  if (!confirm(`anda akan menyimpan file pada "${category}" apakah anda yakin ?`)){
    alert("anda membatalkan penyimanan");
    return;
  }

  console.log("kirim data")

  const config = {
    nodes: nodes,
    limitWord: parseInt(document.getElementById('limitWord').value)
  };
  //const dataNodeConfig = JSON.stringify(config, null, 2);
  const dataNodeConfig = JSON.stringify(config);

  //console.log(dataNodeConfig)
  //console.log(category)

  //downloadFile(data, 'config.json');



  // Kirim data ke backend
  fetch("http://localhost:8000/admin/katagori/saveDraf", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      katagoriReview: category,
      jsonSave: dataNodeConfig // Ini harus string JSON, bukan string teks
    })
  })
    .then(response => response.json())
    .then(data => {
      console.log("Response from server:", data);
      alert("Data berhasil disimpan!");
    })
    .catch(error => {
      console.error("Error:", error);
      alert("Gagal menyimpan data!");
    });



}

function exportJSON() {
  const category = document.getElementById('categorySelect').value;
  if (!category) {
    alert('Pilih kategori terlebih dahulu!');
    return;
  }

  if (!confirm(`anda akan menyimpan file pada "${category}" apakah anda yakin ?`)){
    alert("anda membatalkan penyimanan");
    return;
  }

  const config = {
    nodes: nodes,
    limitWord: parseInt(document.getElementById('limitWord').value)
  };
  //const dataNodeConfig = JSON.stringify(config, null, 2);
  const dataNodeConfig = JSON.stringify(config);

  // const dataJsonCompiled = JSON.stringify(generateCompiledJSON(), null, 2);
  const dataJsonCompiled = JSON.stringify(generateCompiledJSON());


  console.log(category)
  console.log(dataJsonCompiled)
  console.log(dataNodeConfig)


  // Kirim data ke backend
  fetch("http://localhost:8000/admin/katagori/updateNode", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      katagoriReview: category,
      jsonSave: dataNodeConfig, 
      jsonCompiled:dataJsonCompiled
    })
  })
    .then(response => response.json())
    .then(data => {
      console.log("Response from server:", data);
      alert("Data berhasil disimpan!");
    })
    .catch(error => {
      console.error("Error:", error);
      alert("Gagal menyimpan data!");
    });
}

function downloadFile(data, filename) {
  const blob = new Blob([data], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

// Initial draw
draw();
updateJSONPreview();

// Fungsi baru untuk load kategori
async function fetchCategories() {
  try {
    const response = await fetch('http://localhost:8000/admin/katagori/semuaData');
    const data = await response.json();
    const select = document.getElementById('categorySelect');

    data.katagori.forEach(kat => {
      const option = document.createElement('option');
      option.value = kat;
      option.textContent = kat;
      select.appendChild(option);
    });
  } catch (error) {
    alert('Gagal memuat kategori: ' + error.message);
  }
}

// Fungsi baru untuk load graph
async function loadCategory() {
  const category = document.getElementById('categorySelect').value;
  if (!category) {
    alert('Pilih kategori terlebih dahulu!');
    return;
  }

  try {
    const response = await fetch(`http://localhost:8000/admin/katagori/${category}`);
    const savedData = await response.json();

    //console.log(savedData);

    // Konversi data dari server ke format nodes
    const convertedNodes = {};

    // Convert nodes
    Object.entries(savedData.nodes).forEach(([id, nodeData]) => {
      convertedNodes[id] = {
        id: id,
        name: nodeData.name,
        x: nodeData.x,
        y: nodeData.y,
        connections: nodeData.connections
      };
    });

    nodes = convertedNodes;
    document.getElementById('limitWord').value = savedData.limitWord;

    updateJSONPreview();
    draw();
    alert('Graph berhasil dimuat!');
  } catch (error) {
    alert('Gagal memuat graph: ' + error.message);
  }
}

fetchCategories();


function downloadCompiledFile() {
  const category = document.getElementById('categorySelect').value;
  if (!category) {
    alert('Pilih kategori terlebih dahulu!');
    return;
  }

  const config = {
    nodes: nodes,
    limitWord: parseInt(document.getElementById('limitWord').value)
  };

  //const dataJsonCompiled = JSON.stringify(generateCompiledJSON(), null, 2);
  const dataJsonCompiled = JSON.stringify(generateCompiledJSON());

  downloadFile(dataJsonCompiled,`${category}_compiled.json`);
}

function downloadRawFile() {
   const category = document.getElementById('categorySelect').value;
  if (!category) {
    alert('Pilih kategori terlebih dahulu!');
    return;
  }

  const config = {
    nodes: nodes,
    limitWord: parseInt(document.getElementById('limitWord').value)
  };

  //const dataNodeConfig = JSON.stringify(config, null, 2);
  const dataNodeConfig = JSON.stringify(config);

  downloadFile(dataNodeConfig,`${category}_raw.json`);
}
