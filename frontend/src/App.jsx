import React, { useState } from 'react';
import { Zap, Copy, Check } from 'lucide-react';

const API_URL = 'http://localhost:5000/api';

function App() {
  const [originalCode, setOriginalCode] = useState('');
  const [fixedCode, setFixedCode] = useState('// fixed code will appear here');
  const [language, setLanguage] = useState('python');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);

  const languages = ['python', 'javascript', 'java', 'cpp', 'typescript'];

  const handleFix = async () => {
    if (!originalCode.trim()) {
      alert('Please enter code to fix');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/fix`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: originalCode, language })
      });

      const data = await response.json();

      if (data.success) {
        setResult(data.result);
        setFixedCode(data.result.fixedCode);
      } else {
        alert('Fix failed: ' + data.error);
      }
    } catch (error) {
      alert('Server error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(fixedCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-black text-white">
      {/* Header */}
      <header className="border-b border-gray-700 bg-gray-900/50 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Zap className="w-8 h-8 text-blue-500" />
              <h1 className="text-2xl font-bold">Code Fixer & Optimizer</h1>
            </div>
            <p className="text-sm text-gray-400">AI-Powered Code Enhancement</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Controls */}
        <div className="flex items-center space-x-4 mb-6">
          <div>
            <label className="block text-sm text-gray-400 mb-2">Language</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {languages.map((lang) => (
                <option key={lang} value={lang}>
                  {lang.charAt(0).toUpperCase() + lang.slice(1)}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleFix}
            disabled={loading}
            className="mt-6 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 px-8 py-2 rounded-lg font-semibold transition-colors flex items-center space-x-2"
          >
            <Zap className="w-5 h-5" />
            <span>{loading ? 'Fixing...' : 'Detect & Fix'}</span>
          </button>
        </div>

        {/* Code Editors */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Original Code */}
          <div>
            <h2 className="text-xl font-semibold mb-4">Original Code</h2>
            <textarea
              value={originalCode}
              onChange={(e) => setOriginalCode(e.target.value)}
              placeholder="Paste your code here..."
              className="w-full h-96 bg-gray-900 border border-gray-700 rounded-lg p-4 font-mono text-sm text-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
            />
          </div>

          {/* Fixed Code */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold">Fixed Code</h2>
              <button
                onClick={copyToClipboard}
                className="flex items-center space-x-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
              >
                {copied ? (
                  <>
                    <Check className="w-4 h-4 text-green-500" />
                    <span className="text-sm">Copied!</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-4 h-4" />
                    <span className="text-sm">Copy</span>
                  </>
                )}
              </button>
            </div>
            <textarea
              value={fixedCode}
              readOnly
              className="w-full h-96 bg-gray-900 border border-gray-700 rounded-lg p-4 font-mono text-sm text-green-400 focus:outline-none resize-none"
            />
          </div>
        </div>

        {/* Results Panel */}
        {result && (
          <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Analysis Results</h3>

            {result.hasSyntaxError && result.syntaxError && (
              <div className="bg-red-900/20 border border-red-500/50 rounded-lg p-4 mb-4">
                <p className="text-red-400 font-semibold">⚠️ Syntax Error Detected</p>
                <p className="text-sm text-red-300 mt-2">
                  {result.syntaxError.line && `Line ${result.syntaxError.line}: `}
                  {result.syntaxError.message}
                </p>
              </div>
            )}

            {result.improvements.length > 0 && (
              <div className="bg-green-900/20 border border-green-500/50 rounded-lg p-4 mb-4">
                <p className="text-green-400 font-semibold mb-3">
                  ✨ Improvements Applied ({result.improvements.length})
                </p>
                <ul className="space-y-2">
                  {result.improvements.map((imp, idx) => (
                    <li key={idx} className="text-sm text-green-300 flex items-start">
                      <span className="text-green-500 mr-2">•</span>
                      {imp}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="bg-blue-900/20 border border-blue-500/50 rounded-lg p-4">
              <p className="text-blue-400 font-semibold mb-2">💡 Explanation</p>
              <p className="text-sm text-blue-300 whitespace-pre-line">
                {result.explanation}
              </p>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-700 mt-12">
        <div className="max-w-7xl mx-auto px-6 py-4 text-center text-sm text-gray-500">
          Code Fixer & Optimizer - MCA Project 2025 | Braston D'Souza (4SO24MC017)
        </div>
      </footer>
    </div>
  );
}

export default App;