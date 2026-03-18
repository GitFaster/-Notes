from flask import Flask, render_template_string, jsonify
import os

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config['ENV'] = os.getenv('FLASK_ENV', 'production')
    app.config['DEBUG'] = app.config['ENV'] == 'development'

    HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>StackLogic | Professional Performance Protocols</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
        body { background-color: #F3F4F6; color: #0F172A; font-family: 'Plus Jakarta Sans', sans-serif; }
        .glass { background: #FFFFFF; border: 1px solid #E5E7EB; box-shadow: 0 10px 30px rgba(15,23,42,0.05); }
        .step { display: none; }
        .step.active { display: block; animation: slideUp 0.4s ease; }
        @keyframes slideUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .card-select { cursor: pointer; transition: all 0.2s ease; border: 2px solid #E5E7EB; background: #F9FAFB; }
        .card-select:hover { border-color: #CBD5E1; background: #F1F5F9; }
        .card-select.selected { border-color: #0F172A; background: #FFFFFF; }
        .gradient-text { color: #0F172A; }
.btn-fancy {
  background: #EA580C; /* orange-600 */
  color: #FFFFFF;
  transition: all 0.2s ease;
  box-shadow: 0 6px 14px rgba(234, 88, 12, 0.25);
}
.btn-fancy:hover {
  background: #C2410C; /* orange-700 */
  box-shadow: 0 8px 18px rgba(234, 88, 12, 0.35);
}
.btn-fancy[disabled] {
  opacity: 0.5;
  cursor: not-allowed;
  box-shadow: none;
}
/* Secondary button (outline) */
.btn-secondary {
  background: transparent;
  color: #0F172A;
  border: 1.5px solid #CBD5E1; /* slate-300 */
  transition: all 0.2s ease;
}
.btn-secondary:hover {
  background: #F1F5F9; /* slate-100 */
  border-color: #94A3B8; /* slate-400 */
}
.btn-secondary[disabled] {
  opacity: 0.5;
  cursor: not-allowed;
}
        input { background: #FFFFFF; color: #0F172A; border: 1px solid #E5E7EB; }
        label { color: #64748B; }
        .field-error { border-color: rgba(239,68,68,0.7) !important; }
        .hidden { display: none; }
    </style>
</head>
<body class="antialiased">

<div id="progress" class="sticky top-0 z-40 w-full bg-white border-b border-gray-200">
  <div class="max-w-4xl mx-auto px-6 py-3">
      <div class="flex items-center justify-between gap-3">
          <div class="flex-1">
            <div class="h-2 w-full bg-gray-200 rounded-full overflow-hidden">
              <div id="progress-bar" class="h-2 bg-slate-900 rounded-full transition-all duration-500 ease-out" style="width: 20%"></div>
            </div>
            <div class="mt-2 text-[10px] uppercase tracking-widest text-slate-500"><span id="progress-label">Step 1 of 5</span></div>
          </div>
          <button onclick="resetAssessment()" class="text-[10px] uppercase tracking-widest text-slate-400 hover:text-slate-200 transition">Reset</button>
      </div>
  </div>
</div>

    <nav class="sticky top-0 z-50 border-b border-gray-200 bg-white">
        <div class="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="bg-slate-900 p-2 rounded-lg">
                    <i data-lucide="zap" class="w-5 h-5 text-white"></i>
                </div>
                <h1 class="text-xl font-extrabold tracking-tighter uppercase italic">STACK<span class="font-light text-slate-500">LOGIC</span></h1>
            </div>
            <div class="hidden md:flex gap-8 text-[10px] font-bold uppercase tracking-widest text-slate-500">
                <span>SARMS</span><span>Peptides</span><span>Hormones</span><span>Health</span>
            </div>
        </div>
    </nav>

    <main class="max-w-4xl mx-auto px-6 py-16">
        
        <section id="step1" class="step active text-center">
            <h2 class="text-5xl md:text-6xl font-extrabold mb-6 leading-tight text-slate-900">Precision Performance <br/>Diagnostics.</h2>
            <p class="text-slate-500 max-w-2xl mx-auto mb-12 leading-relaxed">Unlock pharmaceutical-grade optimization protocols. Our logic engine analyzes your physiological data to recommend the most effective SARMS, Peptides, and TRT stacks.</p>
            
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-12">
                <div class="glass p-6 rounded-2xl text-left">
                    <h4 class="text-orange-500 font-bold mb-2">SARMS</h4>
                    <p class="text-[11px] text-slate-500">Selective Androgen Receptor Modulators for lean mass and fat oxidation without traditional side effects.</p>
                </div>
                <div class="glass p-6 rounded-2xl text-left">
                    <h4 class="text-orange-500 font-bold mb-2">TESTOSTERONE</h4>
                    <p class="text-[11px] text-slate-500">Foundation of all optimization. Optimized for bio-availability and muscle protein synthesis.</p>
                </div>
                <div class="glass p-6 rounded-2xl text-left">
                    <h4 class="text-orange-500 font-bold mb-2">TB-500 / BPC</h4>
                    <p class="text-[11px] text-slate-500">Advanced tissue repair and cellular regeneration for rapid injury recovery.</p>
                </div>
            </div>

            <button onclick="nextStep(2)" class="btn-fancy px-12 py-5 rounded-full text-sm font-bold uppercase tracking-widest">Begin Assessment</button>
        </section>

        <section id="step2" class="step">
            <div class="glass p-10 rounded-[2.5rem] max-w-2xl mx-auto">
                <h3 class="text-2xl font-bold mb-8 text-center">Select Experience Level</h3>
                <div class="grid gap-4">
                    <div onclick="selectExp('Beginner', this)" class="card-select p-6 rounded-2xl">
                        <span class="block text-lg font-bold">Beginner</span>
                        <span class="text-sm text-slate-500">First-time optimization protocols.</span>
                    </div>
                    <div onclick="selectExp('Intermediate', this)" class="card-select p-6 rounded-2xl">
                        <span class="block text-lg font-bold">Intermediate</span>
                        <span class="text-sm text-slate-500">1-3 completed clinical cycles.</span>
                    </div>
                    <div onclick="selectExp('Advanced', this)" class="card-select p-6 rounded-2xl">
                        <span class="block text-lg font-bold">Advanced</span>
                        <span class="text-sm text-slate-500">4+ cycles / Experienced bio-hacker.</span>
                    </div>
                </div>
                <button id="btn-step2" onclick="handleContinue(3)" class="btn-fancy w-full mt-10 py-5 rounded-2xl text-sm font-bold uppercase tracking-widest" disabled>Continue</button>
            </div>
        </section>

<section id="step3" class="step">
    <div class="glass p-10 rounded-[2.5rem] max-w-2xl mx-auto">
        <h3 class="text-2xl font-bold mb-8 text-center">Select Primary Goal</h3>
        <div class="grid gap-4">
            <div onclick="selectGoal('Recomposition', this)" class="card-select p-6 rounded-2xl">
                <span class="block text-lg font-bold">Body Recomposition</span>
                <span class="text-sm text-slate-500">Build lean mass while reducing fat.</span>
            </div>
            <div onclick="selectGoal('Cutting', this)" class="card-select p-6 rounded-2xl">
                <span class="block text-lg font-bold">Cutting</span>
                <span class="text-sm text-slate-500">Prioritize fat loss and definition.</span>
            </div>
            <div onclick="selectGoal('Bulking', this)" class="card-select p-6 rounded-2xl">
                <span class="block text-lg font-bold">Lean Bulking</span>
                <span class="text-sm text-slate-500">Maximize muscle accrual with minimal fat gain.</span>
            </div>
            <div onclick="selectGoal('Recovery', this)" class="card-select p-6 rounded-2xl">
                <span class="block text-lg font-bold">Recovery / Rehab</span>
                <span class="text-sm text-slate-500">Accelerate tissue repair and reduce inflammation.</span>
            </div>
        </div>
        <button id="btn-step3" onclick="handleContinue(4)" class="btn-fancy w-full mt-10 py-5 rounded-2xl text-sm font-bold uppercase tracking-widest" disabled>Continue</button>
    </div>
</section>

<section id="step4" class="step">
    <div class="glass p-10 rounded-[2.5rem] max-w-2xl mx-auto">
        <h3 class="text-2xl font-bold mb-8 text-center">Biomarkers (Basic)</h3>
        <div class="grid gap-4">
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="text-[10px] uppercase tracking-widest text-slate-500">Age</label>
                    <input id="age" type="number" min="16" max="90" placeholder="28" class="mt-1 w-full p-3 rounded-xl bg-white border border-gray-200 text-sm"/>
                    <span id="err-age" class="text-[10px] text-red-400 hidden">Enter a value between 16 and 90.</span>
                </div>
                <div>
                    <label class="text-[10px] uppercase tracking-widest text-slate-500">Weight (kg)</label>
                    <input id="weight" type="number" min="40" max="200" placeholder="80" class="mt-1 w-full p-3 rounded-xl bg-white border border-gray-200 text-sm"/>
                    <span id="err-weight" class="text-[10px] text-red-400 hidden">Enter a value between 40 and 200 kg.</span>
                </div>
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="text-[10px] uppercase tracking-widest text-slate-500">Resting HR</label>
                    <input id="rhr" type="number" min="35" max="120" placeholder="58" class="mt-1 w-full p-3 rounded-xl bg-white border border-gray-200 text-sm"/>
                    <span id="err-rhr" class="text-[10px] text-red-400 hidden">Enter a value between 35 and 120 bpm.</span>
                </div>
                <div>
                    <label class="text-[10px] uppercase tracking-widest text-slate-500">Sleep (hrs)</label>
                    <input id="sleep" type="number" step="0.1" min="3" max="12" placeholder="7.5" class="mt-1 w-full p-3 rounded-xl bg-white border border-gray-200 text-sm"/>
                    <span id="err-sleep" class="text-[10px] text-red-400 hidden">Enter a value between 3 and 12 hours.</span>
                </div>
            </div>
            <div>
                <label class="text-[10px] uppercase tracking-widest text-slate-500">Training Frequency (days/week)</label>
                <input id="freq" type="number" min="0" max="14" placeholder="5" class="mt-1 w-full p-3 rounded-xl bg-white border border-gray-200 text-sm"/>
                <span id="err-freq" class="text-[10px] text-red-400 hidden">Enter a value between 0 and 14 days.</span>
            </div>
        </div>
        <button id="btn-step4" onclick="handleContinue(5)" class="btn-fancy w-full mt-10 py-5 rounded-2xl text-sm font-bold uppercase tracking-widest" disabled>See Results</button>
    </div>
</section>

<section id="step5" class="step">
    <div class="grid md:grid-cols-3 gap-8">
        <div class="md:col-span-2 space-y-6">
            <div class="bg-white text-slate-900 p-10 rounded-[2.5rem] shadow-lg border border-gray-200">
                <h4 class="text-[10px] font-black uppercase tracking-[0.2em] text-orange-600 mb-4">Recommended Protocol</h4>
                <h2 id="res-title" class="text-4xl font-extrabold italic tracking-tighter mb-2 underline decoration-orange-500 underline-offset-8">--</h2>
                <div class="text-xs text-slate-500 mb-6">
                  <span id="res-meta">Confidence: --%</span>
                  <span id="res-category" class="ml-3 inline-flex items-center px-2 py-1 rounded-md bg-slate-100 text-slate-700 font-semibold"></span>
                </div>
                <div id="res-desc" class="text-sm font-medium text-slate-600 space-y-3 mb-10"></div>
                <div class="p-6 bg-slate-50 rounded-2xl border border-slate-200">
                    <h5 class="text-[10px] font-black text-slate-400 uppercase mb-2">Protocol Hardware</h5>
                    <ul id="hardware-list" class="text-xs font-bold space-y-2"></ul>
                </div>
                <div class="mt-6 flex flex-wrap gap-3">
                    <button onclick="copyProtocol()" class="btn-fancy px-4 py-3 rounded-xl text-[11px] font-bold uppercase tracking-widest">Copy Protocol</button>
                    <button onclick="shareProtocol()" class="btn-secondary px-4 py-3 rounded-xl text-[11px] font-bold uppercase tracking-widest">Share</button>
                </div>
            </div>
            <p class="text-[10px] text-center text-slate-500 italic">StackLogic is a diagnostic tool for educational purposes only.</p>
        </div>
        <div class="space-y-6">
            <div class="glass p-8 rounded-[2rem]">
                <div class="bg-orange-600/10 p-4 rounded-xl mb-6 text-center">
                    <i data-lucide="shopping-cart" class="mx-auto w-8 h-8 text-orange-500 mb-2"></i>
                    <span class="text-[10px] font-black text-orange-500 uppercase">External Fulfillment</span>
                </div>
                <h4 class="text-xl font-bold mb-2">Ready to Start?</h4>
                <p class="text-xs text-slate-500 leading-relaxed mb-8">This protocol is supported by our primary distribution partner. You can acquire all compounds and hardware at the link below.</p>
                <a href="https://www.alphaceuticles-canada.de/" target="_blank" class="btn-fancy flex items-center justify-center gap-2 py-5 rounded-2xl text-[10px] font-bold uppercase tracking-widest text-white no-underline">
                    Visit Alpha Ceuticles <i data-lucide="external-link" class="w-4 h-4"></i>
                </a>
                <p class="text-[9px] text-center mt-6 text-slate-500">Secure Canadian Shipping & Lab Tested Purity</p>
            </div>
        </div>
    </div>
</section>

    </main>

    <script>
        let userData = { exp: '', goal: '', age: null, weight: null, rhr: null, sleep: null, freq: null };

        function nextStep(s) {
            document.querySelectorAll('.step').forEach(el => el.classList.remove('active'));
            document.getElementById('step'+s).classList.add('active');
            lucide.createIcons();
            window.scrollTo(0,0);
            updateProgress(s);
            if(s === 5) renderProtocol();
        }

        function selectExp(val, el) {
            userData.exp = val;
            document.querySelectorAll('.card-select').forEach(c => c.classList.remove('selected'));
            el.classList.add('selected');
            const btn = document.getElementById('btn-step2');
            if (btn) btn.disabled = false;
          }

        function selectGoal(val, el) {
            userData.goal = val;
            document.querySelectorAll("#step3 .card-select").forEach(c => c.classList.remove("selected"));
            el.classList.add("selected");
            const btn = document.getElementById('btn-step3');
            if (btn) btn.disabled = false;
          }

          function updateProgress(step) {
            const total = 5;
            const pct = Math.max(20, Math.min(100, (step/total)*100));
            document.getElementById("progress-bar").style.width = pct + "%";
            document.getElementById("progress-label").innerText = `Step ${step} of ${total}`;
          }

  function setError(el, errEl, hasError) {
    if (hasError) {
      el.classList.add('field-error');
      errEl.classList.remove('hidden');
    } else {
      el.classList.remove('field-error');
      errEl.classList.add('hidden');
    }
  }

  function biomarkerValid() {
  const ageEl = document.getElementById("age");
  const weightEl = document.getElementById("weight");
  const rhrEl = document.getElementById("rhr");
  const sleepEl = document.getElementById("sleep");
  const freqEl = document.getElementById("freq");

  const ageStr = ageEl.value.trim();
  const weightStr = weightEl.value.trim();
  const rhrStr = rhrEl.value.trim();
  const sleepStr = sleepEl.value.trim();
  const freqStr = freqEl.value.trim();

  const age = ageStr === '' ? null : parseInt(ageStr);
  const weight = weightStr === '' ? null : parseFloat(weightStr);
  const rhr = rhrStr === '' ? null : parseInt(rhrStr);
  const sleep = sleepStr === '' ? null : parseFloat(sleepStr);
  const freq = freqStr === '' ? null : parseInt(freqStr);

  // Only flag errors if a value is provided and out of range
  const e1 = age !== null && (isNaN(age) || age < 16 || age > 90);
  const e2 = weight !== null && (isNaN(weight) || weight < 40 || weight > 200);
  const e3 = rhr !== null && (isNaN(rhr) || rhr < 35 || rhr > 120);
  const e4 = sleep !== null && (isNaN(sleep) || sleep < 3 || sleep > 12);
  const e5 = freq !== null && (isNaN(freq) || freq < 0 || freq > 14);

  setError(ageEl, document.getElementById('err-age'), e1);
  setError(weightEl, document.getElementById('err-weight'), e2);
  setError(rhrEl, document.getElementById('err-rhr'), e3);
  setError(sleepEl, document.getElementById('err-sleep'), e4);
  setError(freqEl, document.getElementById('err-freq'), e5);

  // Valid if no errors (empty is allowed)
  return !(e1 || e2 || e3 || e4 || e5);
}

          function validate(step) {
            if (step === 3) {
              return !!userData.exp;
            }
            if (step === 4) {
              return !!userData.goal;
            }
            if (step === 5) {
              const ok = biomarkerValid();
              if (!ok) return false;
              const ageStr = document.getElementById("age").value.trim();
              const weightStr = document.getElementById("weight").value.trim();
              const rhrStr = document.getElementById("rhr").value.trim();
              const sleepStr = document.getElementById("sleep").value.trim();
              const freqStr = document.getElementById("freq").value.trim();

              userData.age = ageStr === '' ? null : parseInt(ageStr);
              userData.weight = weightStr === '' ? null : parseFloat(weightStr);
              userData.rhr = rhrStr === '' ? null : parseInt(rhrStr);
              userData.sleep = sleepStr === '' ? null : parseFloat(sleepStr);
              userData.freq = freqStr === '' ? null : parseInt(freqStr);
              return true;
            }
            return true;
          }

          function handleContinue(next) {
            if (!validate(next)) {
              alert("Please complete the required fields before continuing.");
              return;
            }
            nextStep(next);
          }

          function computeProtocol(data) {
  // Scoring and category selection
  let confidence = 70;
  let blocks = [];
  let hardware = [];
  let category = 'General'; // SARMs | Peptides | Anabolics | Blend

  // Normalize possibly-null values
  const ageVal = (typeof data.age === 'number') ? data.age : null;
  const weightVal = (typeof data.weight === 'number') ? data.weight : null;
  const rhrVal = (typeof data.rhr === 'number') ? data.rhr : null;
  const sleepVal = (typeof data.sleep === 'number') ? data.sleep : null;
  const freqVal = (typeof data.freq === 'number') ? data.freq : 0;

  const recoveryScore = (sleepVal !== null && sleepVal >= 7 ? 1 : 0) + (rhrVal !== null && rhrVal < 65 ? 1 : 0);
  const trainingScore = Math.min(6, freqVal || 0);

  if (data.exp === 'Advanced') confidence += 10;
  if (data.goal === 'Recomposition') confidence += 5;
  if (data.goal === 'Recovery') confidence -= 5;
  if (recoveryScore === 0) confidence -= 10;
  confidence = Math.max(40, Math.min(95, confidence));

  // Determine category preference for Bulking
  // - Beginners: prefer SARMs or Peptides
  // - Intermediate: SARMs or Blend
  // - Advanced: Anabolics or Blend
  if (data.goal === 'Bulking') {
    if (data.exp === 'Beginner') {
      category = recoveryScore === 0 ? 'Peptides' : 'SARMs';
    } else if (data.exp === 'Intermediate') {
      category = trainingScore >= 4 ? 'Blend' : 'SARMs';
    } else if (data.exp === 'Advanced') {
      category = trainingScore >= 4 ? 'Anabolics' : 'Blend';
    } else {
      category = 'SARMs';
    }
  } else if (data.goal === 'Cutting') {
    category = 'SARMs';
  } else if (data.goal === 'Recovery') {
    category = 'Peptides';
  } else if (data.goal === 'Recomposition') {
    category = data.exp === 'Advanced' ? 'Blend' : 'SARMs';
  }

  // Base stacks by goal/experience/category
  if (data.goal === 'Recovery') {
    blocks.push('• <strong>TB-500:</strong> 5mg/week (Cellular Repair)');
    blocks.push('• <strong>BPC-157:</strong> 500mcg/day (Tissue Healing)');
    if (data.exp === 'Advanced') {
      blocks.push('• <strong>GH Secretagogue (MK-677):</strong> 10-20mg/day (Recovery & Sleep Quality)');
    }
    hardware.push('+ 31G Insulin Needles', '+ Alcohol Prep Pads', '+ 2ml Bac Water');
  } else if (data.goal === 'Bulking') {
    if (category === 'SARMs') {
      // Bulking via SARMs emphasis
      blocks.push('• <strong>LGD-4033:</strong> 5-10mg/day (Lean Mass)');
      blocks.push('• <strong>RAD-140:</strong> 10-15mg/day (Strength & Power)');
      if (recoveryScore <= 1) blocks.push('• <strong>MK-677 (optional):</strong> 10-20mg/day (Appetite & GH)');
      hardware.push('+ Oral Pipettes');
    } else if (category === 'Peptides') {
      // Bulking via peptides emphasis
      blocks.push('• <strong>CJC-1295 (no DAC) + Ipamorelin:</strong> 100/100mcg 2-3x/day (GH Pulses)');
      blocks.push('• <strong>IGF-1 LR3 (optional):</strong> 20-40mcg post-workout (Hypertrophy Support)');
      hardware.push('+ 31G Insulin Needles', '+ Alcohol Prep Pads', '+ Bacteriostatic Water');
    } else if (category === 'Anabolics') {
      // Bulking via anabolics emphasis (Advanced)
      blocks.push('• <strong>Test-E:</strong> 400-500mg/week (Anabolic Foundation)');
      blocks.push('• <strong>Deca (Nandrolone Decanoate):</strong> 200-300mg/week (Joint Support & Mass)');
      blocks.push('• <strong>Oral kickstart (Dianabol):</strong> 20-30mg/day for 4-6 weeks (Optional)');
      hardware.push('+ 25G Injection Pack', '+ Alcohol Prep Pads');
    } else { // Blend
      blocks.push('• <strong>Test-E:</strong> 300-400mg/week (Foundation)');
      blocks.push('• <strong>LGD-4033:</strong> 5-10mg/day (Lean Mass)');
      blocks.push('• <strong>MK-677:</strong> 10-20mg/day (GH & Appetite)');
      hardware.push('+ 25G Injection Pack', '+ Oral Pipettes', '+ Alcohol Prep Pads');
    }
  } else if (data.exp === 'Advanced') {
    if (data.goal === 'Cutting') {
      blocks.push('• <strong>Test-E:</strong> 250-300mg/week (Maintenance Anabolism)');
      blocks.push('• <strong>GW-501516:</strong> 10-20mg/day (Endurance & Lipid Support)');
      blocks.push('• <strong>SR9009:</strong> 20-30mg/day split (Metabolic Support)');
      hardware.push('+ 25G Injection Pack', '+ Oral Pipettes', '+ Bacteriostatic Water');
    } else { // Recomposition default (advanced)
      blocks.push('• <strong>Test-E:</strong> 300-400mg/week (Foundation)');
      blocks.push('• <strong>RAD-140:</strong> 10-20mg/day (Lean Mass)');
      blocks.push('• <strong>LGD-4033:</strong> 5-10mg/day (Strength)');
      hardware.push('+ 25G Injection Pack', '+ Oral Pipettes', '+ Bacteriostatic Water');
    }
  } else {
    // Beginner/Intermediate defaults by goal
    if (data.goal === 'Cutting') {
      blocks.push('• <strong>Ostarine (MK-2866):</strong> 10-20mg/day (Cutting Support)');
      blocks.push('• <strong>GW-501516:</strong> 10-20mg/day (Cardio & Lipids)');
      hardware.push('+ Oral Pipettes');
    } else if (data.goal === 'Recomposition') {
      blocks.push('• <strong>Ostarine (MK-2866):</strong> 10-20mg/day (Recomp)');
      blocks.push('• <strong>RAD-140 (low-moderate):</strong> 5-10mg/day (Strength)');
      hardware.push('+ Oral Pipettes');
    } else { // default
      blocks.push('• <strong>TB-500:</strong> 5mg/week (Cellular Repair)');
      blocks.push('• <strong>BPC-157:</strong> 250-500mcg/day (Tissue Healing)');
      hardware.push('+ 31G Insulin Needles', '+ Alcohol Prep Pads');
    }
  }

  // Adjustments based on recovery/training
  if (recoveryScore === 0) {
    blocks.push('• <em>Note:</em> Low recovery markers detected (sleep/RHR). Reduce intensity and prioritize sleep hygiene for 2 weeks.');
  }
  if (trainingScore < 3) {
    blocks.push('• <em>Note:</em> Training frequency is low. Consider a progressive plan (3-5 days/week) to maximize outcomes.');
  }

  // Title shows goal and category when relevant
  const titleBase = data.goal || 'General';
  const title = titleBase + (data.goal === 'Bulking' ? ` • ${category}` : '');

  return { title: `${title} Protocol`, blocks, hardware, confidence, category };
}

          function renderProtocol() {
            const title = document.getElementById('res-title');
            const desc = document.getElementById('res-desc');
            const hardware = document.getElementById('hardware-list');
            const meta = document.getElementById('res-meta');
            const cat = document.getElementById('res-category');

            const res = computeProtocol(userData);
            title.innerText = res.title;
            meta.innerHTML = `Confidence: ${res.confidence}%`;
            cat.innerText = res.category && (userData.goal === 'Bulking' ? res.category : '');
            desc.innerHTML = res.blocks.map(b => `<p>${b}</p>`).join('');
            hardware.innerHTML = res.hardware.map(h => `<li>${h}</li>`).join('');
          }

          function copyProtocol() {
            const title = document.getElementById('res-title').innerText;
            const meta = document.getElementById('res-meta').innerText;
            const desc = Array.from(document.querySelectorAll('#res-desc p')).map(p => p.innerText).join('\\n');
            const hw = Array.from(document.querySelectorAll('#hardware-list li')).map(li => li.innerText).join('\\n');
            const text = `${title}\\n${meta}\\n\\n${desc}\\n\\nHardware:\\n${hw}`;
            navigator.clipboard.writeText(text).then(() => { alert('Protocol copied to clipboard.'); });
          }

          function shareProtocol() {
            const title = document.getElementById('res-title').innerText;
            const meta = document.getElementById('res-meta').innerText;
            const desc = Array.from(document.querySelectorAll('#res-desc p')).map(p => p.innerText).join('\\n');
            const text = `${title}\\n${meta}\\n\\n${desc}`;
            if (navigator.share) {
              navigator.share({ title: 'StackLogic Protocol', text }).catch(() => {});
            } else {
              copyProtocol();
            }
          }

  function attachBiomarkerListeners() {
    const ids = ['age','weight','rhr','sleep','freq'];
    ids.forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener('input', () => {
        const valid = biomarkerValid();
        const btn = document.getElementById('btn-step4');
        if (btn) btn.disabled = !valid;
        // persist partial inputs
        localStorage.setItem('stacklogic_userData', JSON.stringify({ ...userData,
          age: parseInt(document.getElementById("age").value) || null,
          weight: parseFloat(document.getElementById("weight").value) || null,
          rhr: parseInt(document.getElementById("rhr").value) || null,
          sleep: parseFloat(document.getElementById("sleep").value) || null,
          freq: parseInt(document.getElementById("freq").value) || null,
        }));
      });
    });
  }

  function persistState() {
    localStorage.setItem('stacklogic_userData', JSON.stringify(userData));
  }

  function resetAssessment() {
    // Clear storage
    localStorage.removeItem('stacklogic_userData');
    localStorage.removeItem('stacklogic_step');

    // Reset in-memory state
    userData = { exp: '', goal: '', age: null, weight: null, rhr: null, sleep: null, freq: null };

    // Clear selections
    document.querySelectorAll('.card-select').forEach(c => c.classList.remove('selected'));

    // Clear inputs and errors
    ['age','weight','rhr','sleep','freq'].forEach(id => {
      const el = document.getElementById(id);
      const err = document.getElementById('err-' + id);
      if (el) { el.value = ''; el.classList.remove('field-error'); }
      if (err) err.classList.add('hidden');
    });

    // Disable step buttons
    const b2 = document.getElementById('btn-step2'); if (b2) b2.disabled = true;
    const b3 = document.getElementById('btn-step3'); if (b3) b3.disabled = true;
    const b4 = document.getElementById('btn-step4'); if (b4) b4.disabled = true;

    // Go back to step 1 and reset progress
    nextStep(1);
    updateProgress(1);
  }

  function restoreState() {
    try {
      const saved = JSON.parse(localStorage.getItem('stacklogic_userData') || 'null');
      const savedStep = parseInt(localStorage.getItem('stacklogic_step') || '1');
      if (saved) {
        userData = { ...userData, ...saved };
        // restore selections for steps 2/3
        if (userData.exp) {
          const el = Array.from(document.querySelectorAll('#step2 .card-select')).find(n => n.innerText.includes(userData.exp));
          if (el) { el.classList.add('selected'); const b=document.getElementById('btn-step2'); if (b) b.disabled = false; }
        }
        if (userData.goal) {
          const el2 = Array.from(document.querySelectorAll('#step3 .card-select')).find(n => n.innerText.includes(userData.goal.includes('Recomposition')?'Body Recomposition':userData.goal));
          if (el2) { el2.classList.add('selected'); const b2=document.getElementById('btn-step3'); if (b2) b2.disabled = false; }
        }
        // restore biomarker inputs
        if (userData.age != null) document.getElementById('age').value = userData.age;
        if (userData.weight != null) document.getElementById('weight').value = userData.weight;
        if (userData.rhr != null) document.getElementById('rhr').value = userData.rhr;
        if (userData.sleep != null) document.getElementById('sleep').value = userData.sleep;
        if (userData.freq != null) document.getElementById('freq').value = userData.freq;
      }
      // navigate to saved step
      nextStep(isNaN(savedStep) ? 1 : savedStep);
    } catch(_) { nextStep(1); }
  }

  // Save step on navigation
  const _origNextStep = nextStep;
  nextStep = function(s) {
    _origNextStep(s);
    localStorage.setItem('stacklogic_step', String(s));
  }

  // Persist userData on selections
  const _origSelectExp = selectExp;
  selectExp = function(val, el) {
    _origSelectExp(val, el);
    persistState();
  }
  const _origSelectGoal = selectGoal;
  selectGoal = function(val, el) {
    _origSelectGoal(val, el);
    persistState();
  }

        lucide.createIcons();
        attachBiomarkerListeners();
        biomarkerValid();
        restoreState();
    </script>
</body>
</html>
"""

    @app.get('/health')
    def health():
        return jsonify(status='ok')
    @app.get('/')
    def index():
        return render_template_string(HTML_TEMPLATE)

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.getenv('PORT', '7008'))
    app.run(host='0.0.0.0', port=port, debug=app.config['DEBUG'])


