<!doctype html>
<html class="h-full">
<head>
  <meta charset="UTF-8">
  <script src="https://cdn.tailwindcss.com"></script>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Inter', sans-serif; }

    .premium-bg {
      background:
        radial-gradient(circle at 50% 35%, rgba(124,58,237,0.35) 0%, rgba(10,10,25,1) 60%);
      background-color: #070712;
    }

    .ambient-glow {
      background: linear-gradient(135deg, #ff00cc, #7c3aed, #00d4ff);
      filter: blur(80px);
      opacity: 0.6;
      animation: pulse 6s ease-in-out infinite;
    }

    @keyframes pulse {
      0% { opacity: 0.5; transform: scale(1); }
      50% { opacity: 0.7; transform: scale(1.05); }
      100% { opacity: 0.5; transform: scale(1); }
    }

    .glass-text {
      background: linear-gradient(135deg, #ffffff, #cbd5e1);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .grain::after {
      content: "";
      position: absolute;
      inset: 0;
      background-image: url("https://grainy-gradients.vercel.app/noise.svg");
      opacity: 0.05;
      pointer-events: none;
    }
  </style>
</head>

<body class="h-full premium-bg text-white overflow-hidden">

  <section class="relative h-screen flex items-center justify-center text-center px-6 grain">

    <!-- Massive ambient glow -->
    <div class="absolute w-[900px] h-[900px] rounded-full ambient-glow"></div>

    <div class="relative z-10 max-w-4xl">
      
      <h1 class="text-7xl md:text-8xl font-semibold tracking-tight mb-8 glass-text">
        Limitless Design.
      </h1>

      <p class="text-gray-400 text-xl md:text-2xl mb-12 font-light">
        Crafted for creators who demand precision, elegance, and power.
      </p>

      <button class="px-10 py-5 rounded-full bg-white text-black text-lg font-medium hover:scale-105 transition duration-300 shadow-2xl">
        Experience It
      </button>

    </div>

  </section>

</body>
</html>
