const express = require('express');
const cors = require('cors');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = 5000;

app.use(cors());
app.use(express.json({ limit: '10mb' }));

console.log('🚀 AI Code Fixer Backend Starting...');

// Health check
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Code Fixer API Running' });
});

// Fix code endpoint
app.post('/api/fix', async (req, res) => {
  try {
    const { code, language } = req.body;
    
    if (!code || !language) {
      return res.status(400).json({ error: 'Code and language required' });
    }
    
    console.log(`🔧 Fixing ${language} code...`);
    
    const pythonScript = path.join(__dirname, 'ai_engine', 'code_fixer.py');
    const python = spawn('python', [pythonScript]);
    
    let dataString = '';
    let errorString = '';
    
    python.stdin.write(JSON.stringify({ code, language }));
    python.stdin.end();
    
    python.stdout.on('data', (data) => {
      dataString += data.toString();
    });
    
    python.stderr.on('data', (data) => {
      errorString += data.toString();
    });
    
    python.on('close', (exitCode) => {
      if (exitCode !== 0) {
        console.error('❌ Python error:', errorString);
        return res.status(500).json({ 
          error: 'Failed to fix code',
          details: errorString 
        });
      }
      
      try {
        const result = JSON.parse(dataString);
        console.log('✅ Code fixed successfully');
        res.json({ success: true, result });
      } catch (e) {
        console.error('❌ JSON parse error:', e);
        res.status(500).json({ error: 'Invalid response' });
      }
    });
    
  } catch (error) {
    console.error('❌ Server error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.listen(PORT, () => {
  console.log('='.repeat(50));
  console.log(`🚀 Server: http://localhost:${PORT}`);
  console.log(`📡 API: http://localhost:${PORT}/api`);
  console.log('='.repeat(50));
});