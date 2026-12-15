# calculus-cas-architecture
System architecture, mathematical specification, and visual outputs for my A-Level Calculus Visualiser with custom CAS.

# What It Is About
This repo shows how my A-Level Symbolic Calculus Solver works, along with screenshots of the app running. I built it in Python for my OCR Computer Science NEA. Most simple calculators just give you a decimal answer at the end, so I wanted to make one that actually handles the algebra itself. You type in an equation (even things like 17x^2 without needing a * sign), and it works out the exact first and second derivatives, plugs in x-values, or integrates it with limits.

# Why I Built It
In A-Level Maths, differentiating and integrating starts to feel pretty repetitive when you are just applying rules on paper. Building this from scratch helped me understand how a computer actually reads an equation and breaks it down step by step, instead of just approximating numbers.

# What It Can Do
• Reads normal maths input: Handles implicit multiplication like 9x^2 and splits equations into an expression tree (AST) so it gets the order of operations right.
• Differentiation: Works out exact algebraic expressions for f'(x) and f''(x), and evaluates both if you type in an x value like 11.
• Integration: Finds indefinite integrals (+ C) and calculates the definite area when you give it limits like 2,5.
• Clean interface: Built with tkinter so you can test everything in one simple window.

# App Screenshots 
(I'm keeping the raw Python code in a private repo until OCR NEA moderation finishes in August 2027, so only the app outputs are uploaded here.)
1. Differentiation & Evaluating at x = 11
2. Indefinite & Definite Integration [2, 5]

# Built With
• Python 3
• tkinter (GUI)
• Abstract Syntax Trees (AST) & recursive parsing
