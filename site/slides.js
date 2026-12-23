// Stops of the talk: end time in seconds, looping steps, and the speaker notes.
const TALK = [
 {
  "name": "Introduction",
  "stops": [
   {
    "end": 7.5
   },
   {
    "end": 14.8,
    "note": "Welcome. The dots crowding into a line is the whole talk in one picture."
   },
   {
    "end": 21.1,
    "note": "This is the course's bread and butter: two ends pick out a discrete set of modes."
   },
   {
    "end": 25.7,
    "note": "Problem A: heat flowing into a semi-infinite rod. The end is held at T₀."
   },
   {
    "end": 28.0,
    "note": "Problem B: a hot spot spreading on an infinite plate. The radial operator is singular twice."
   },
   {
    "end": 34.1,
    "note": "Problem C: a potential in a wedge. Zoom in or out and it looks the same."
   },
   {
    "end": 40.2,
    "note": "In each problem one variable runs over a domain where the operator has continuous spectrum."
   }
  ]
 },
 {
  "name": "Change of basis",
  "stops": [
   {
    "end": 3.5
   },
   {
    "end": 11.7,
    "note": "Section 2.2: the idea that drives the whole talk, in its simplest form."
   },
   {
    "end": 14.9,
    "note": "A coupled system. The rate of change of u₁ depends on u₂ and vice versa."
   },
   {
    "end": 25.6,
    "note": "The eigenvectors. Along these lines, A only multiplies by λ."
   },
   {
    "end": 36.6,
    "note": "The fast coordinate c₁ dies quickly, c₂ slowly, each on its own. All the difficulty has moved into the change of basis."
   },
   {
    "end": 41.1,
    "note": "Separation of variables, seen as a change of basis. High modes die fast, so the profile smooths."
   },
   {
    "end": 43.1,
    "loop": true,
    "note": "Every section follows these three steps. The index n becomes a continuous k, and the sum an integral."
   }
  ]
 },
 {
  "name": "Fourier",
  "stops": [
   {
    "end": 3.5,
    "note": "On to Fourier: what happens when the rod gets long."
   },
   {
    "end": 8.1,
    "note": "Section 3: Fourier. The idea is to watch a sine series turn into an integral."
   },
   {
    "end": 16.7,
    "note": "Finite rod first, where we know separation of variables works."
   },
   {
    "end": 22.1,
    "note": "Each mode corresponds to one point on the spectrum, spaced π/L apart."
   },
   {
    "end": 30.0,
    "note": "Rewrite the series with Δk. Now it is literally a Riemann sum."
   },
   {
    "end": 38.2,
    "note": "The eigenvalues crowd together until they fill the whole half-line k > 0."
   },
   {
    "end": 44.0,
    "note": "That's the Fourier sine transform pair. It is the sine series in a limit, nothing more."
   },
   {
    "end": 48.0,
    "note": "This is the reason transforms work: the kernel is an eigenfunction."
   },
   {
    "end": 49.3,
    "note": "Transform in x. The PDE becomes a separate ODE for each k."
   },
   {
    "end": 51.8,
    "note": "Solve it in one line."
   },
   {
    "end": 61.4,
    "note": "Inversion gives the complementary error function, the first special function in the report."
   },
   {
    "end": 65.3,
    "note": "Watch the profile spread: the front moves like the square root of time."
   },
   {
    "end": 68.8,
    "note": "Three snapshots. Now rescale the horizontal axis by the diffusion length."
   },
   {
    "end": 73.5,
    "note": "Only one length scale exists: √(κt). This foreshadows the Mellin section."
   }
  ]
 },
 {
  "name": "Laplace",
  "stops": [
   {
    "end": 3.5,
    "note": "Summary, then hand over to Laplace."
   },
   {
    "end": 7.4,
    "note": "Section 4: Laplace. Same rod, but now we transform time, and the complex plane does the work."
   },
   {
    "end": 13.5,
    "note": "Fourier in time fails twice: t starts at 0, and f need not decay."
   },
   {
    "end": 18.3,
    "note": "Substituting s = σ + iω gives the Laplace transform and its inversion along a vertical line."
   },
   {
    "end": 22.4,
    "note": "The kernel eˢᵗ is an eigenfunction of d/dt. One integration by parts gives sF − f(0)."
   },
   {
    "end": 24.0,
    "loop": true,
    "note": "The Bromwich line. In practice we push it to the left; what it sweeps past decides f."
   },
   {
    "end": 27.5
   },
   {
    "end": 37.6,
    "note": "The colours show the phase of U. Each pinwheel is a pole. The poles are −κ times the Dirichlet eigenvalues."
   },
   {
    "end": 45.5,
    "note": "Residues at the poles give exactly the separation-of-variables series. Poles are eigenvalues; residues are eigenmodes."
   },
   {
    "end": 47.5,
    "note": "Compare with the dots in the Fourier section: it is the same crowding, now in the complex plane."
   },
   {
    "end": 51.9,
    "note": "The colours now jump across the negative axis. That seam is the branch cut, and it sits on the continuous spectrum."
   },
   {
    "end": 54.1,
    "loop": true,
    "note": "The keyhole: in along the lower lip, around the origin, out along the upper lip."
   },
   {
    "end": 58.9
   },
   {
    "end": 65.2,
    "note": "The circle gives T₀. The two lips differ by a sign of the square root and give the integral. Substituting r = κk² gives erfc."
   }
  ]
 },
 {
  "name": "Hankel",
  "stops": [
   {
    "end": 3.5,
    "note": "This is the complex-analytic version of the series-to-integral limit. Next: the same story in polar coordinates."
   },
   {
    "end": 12.1,
    "note": "Section 5: the same story as Fourier, now for radial heat flow on an infinite plate."
   },
   {
    "end": 20.75,
    "note": "Radial heat flow on an infinite plate. The coefficient 1/r is singular and the domain is unbounded."
   },
   {
    "end": 22.65,
    "note": "Each Bessel mode is a ring pattern; its kₘ comes from the zeros of J₀. Same picture as the sine modes."
   },
   {
    "end": 29.75,
    "note": "Using the large-x form of J₀: the zeros are π apart, so Δk is about π/R, and the series is a Riemann sum."
   },
   {
    "end": 35.95,
    "note": "Exactly the crowding we saw for the rod and for the poles."
   },
   {
    "end": 40.85,
    "note": "The Hankel pair. Same kernel J₀ and same kind of weight in both directions."
   },
   {
    "end": 49.75,
    "note": "Transform, solve in one line, invert using the Gaussian integral (Appendix A.6)."
   },
   {
    "end": 54.45,
    "note": "Narrow spectrum means wide spot. In 1D the peak decays like 1/√t; here like 1/t, because heat spreads over an area."
   }
  ]
 },
 {
  "name": "Mellin",
  "stops": [
   {
    "end": 3.5,
    "note": "Same three steps, different geometry. Next: Mellin."
   },
   {
    "end": 7.7,
    "note": "Section 6: Mellin. A wedge has no built-in length, so neither Fourier nor Hankel fits."
   },
   {
    "end": 13.2,
    "note": "The only length is a, which comes from the data, not from the equation."
   },
   {
    "end": 21.5,
    "note": "The dashed arcs map onto each other under zooming: the picture is self-similar."
   },
   {
    "end": 27.0,
    "note": "Substitute r = eˣ: r d/dr becomes d/dx, a dilation becomes a translation."
   },
   {
    "end": 33.0,
    "note": "Same mechanism as every section: the operator moves onto the kernel and becomes s squared."
   },
   {
    "end": 34.6,
    "loop": true,
    "note": "The transform converges in the strip; the inversion line sits inside it."
   },
   {
    "end": 41.4
   },
   {
    "end": 46.8,
    "note": "Residue at 0 gives the constant term; residues at −mπ/α give the series."
   },
   {
    "end": 50.8,
    "note": "Outside the step, only the poles to the right contribute. Both series sum to arctangents."
   },
   {
    "end": 53.8,
    "note": "The two series match at r = a, where both equal 1/2 − θ/(2α)."
   },
   {
    "end": 60.3,
    "note": "Lightning rods, sharp electrodes, crack tips: all re-entrant corners."
   },
   {
    "end": 65.0,
    "note": "At a slit, α = 2π, the gradient goes like 1/√r: the crack-tip singularity."
   }
  ]
 },
 {
  "name": "One formula",
  "stops": [
   {
    "end": 3.5,
    "note": "Each variable gets its own operator. Next: the general picture."
   },
   {
    "end": 11.2,
    "note": "Section 7: the general picture. Everything so far comes out of one contour integral."
   },
   {
    "end": 20.2,
    "note": "Every key property in sections 3 to 6 was this one argument. The last two rows are still to come."
   },
   {
    "end": 24.1,
    "note": "φ satisfies the condition at a, ψ the one at b. pW is constant by the Wronskian identity."
   },
   {
    "end": 26.1,
    "loop": true,
    "note": "R is analytic off the real axis, so Cauchy lets us shrink C onto the spectrum."
   },
   {
    "end": 32.2
   },
   {
    "end": 40.1,
    "note": "On a bounded interval G has only poles at the eigenvalues; the residues are the eigenfunction terms."
   },
   {
    "end": 42.5,
    "loop": true,
    "note": "Only the jump of G across the cut survives: G(λ + i0) minus G(λ − i0)."
   },
   {
    "end": 48.0
   },
   {
    "end": 53.2,
    "note": "This is the whole report in one line."
   },
   {
    "end": 54.4,
    "note": "Same five steps each time: ODE, phi and psi, pW, jump, insert."
   }
  ]
 },
 {
  "name": "Kontorovich–Lebedev",
  "stops": [
   {
    "end": 3.5,
    "note": "Next: the payoff. We build the Kontorovich–Lebedev transform from scratch."
   },
   {
    "end": 7.3,
    "note": "Section 8: we use the recipe on a problem none of the four transforms can solve."
   },
   {
    "end": 13.0,
    "note": "Steady diffusion with absorption, or screened potentials. Also the heat equation in a wedge after a Laplace transform in t."
   },
   {
    "end": 16.7,
    "note": "So we apply the recipe from section 7 instead of looking anything up."
   },
   {
    "end": 19.8,
    "note": "Multiply by r² and rescale. The radial operator has the extra ρ²."
   },
   {
    "end": 22.9,
    "note": "The modified Bessel equation. I is the solution regular at zero, K the one that decays."
   },
   {
    "end": 27.4,
    "note": "pW is minus one: no poles at all, only a cut."
   },
   {
    "end": 31.3,
    "note": "On the two lips the order of I flips sign. That jump is the whole transform."
   },
   {
    "end": 38.5,
    "note": "Not looked up: derived. And the operator becomes multiplication by τ², as it must."
   },
   {
    "end": 41.5,
    "note": "Near zero the absorption is negligible and the kernel is Mellin's. Far away it dies like exp(−ρ)."
   },
   {
    "end": 45.1,
    "note": "Recall the Mellin picture."
   },
   {
    "end": 49.8,
    "note": "The angular factor becomes hyperbolic, the inversion runs along the real τ axis, and the poles sit at imπ/α."
   }
  ]
 },
 {
  "name": "Charged disk",
  "stops": [
   {
    "end": 3.5,
    "note": "Next: Mehler–Fock and the charged disk."
   },
   {
    "end": 6.9,
    "note": "Section 9: one of the most practical problems in the report."
   },
   {
    "end": 7.9,
    "note": "Problem E: a thin conducting disk held at V₀. It gives the capacitance of a disk, and the resistance of a contact."
   },
   {
    "end": 12.3,
    "note": "By symmetry the plane outside the disk has zero normal derivative. Mixed conditions on one line: the earlier transforms struggle. We need coordinates in which the disk is a coordinate surface."
   },
   {
    "end": 18.3,
    "note": "Complex analysis provides the coordinates. A conformal map from a strip."
   },
   {
    "end": 22.9,
    "note": "Toroidal coordinates. Curves of constant η are circles round the rim; constant θ are arcs through the rim. The disk is θ = ±π."
   },
   {
    "end": 29.5,
    "note": "Laplace's equation, with the square-root substitution, separates. M is Legendre's operator."
   },
   {
    "end": 33.9,
    "note": "The degree of the Legendre function is now the spectral variable, like the Bessel order for K–L. The same five steps. The weight τ tanh(πτ) is the jump of Q across the cut."
   },
   {
    "end": 38.0,
    "note": "For each τ a constant-coefficient ODE. Matching on the disk gives Result 9.2."
   },
   {
    "end": 40.0,
    "loop": true,
    "note": "Result 9.2 agrees with the classical closed form to about 10⁻¹⁶."
   },
   {
    "end": 47.0,
    "note": "Now zoom out."
   },
   {
    "end": 48.4,
    "note": "u is approximately 2aV₀/(πR). Match to a point charge."
   },
   {
    "end": 54.6,
    "note": "Q equals 8ε₀aV₀. For a 5 cm disk, 3.5 picofarad."
   },
   {
    "end": 56.6,
    "loop": true,
    "note": "Why clean metal contacts still have resistance: copper, a 20 micron spot, about 0.21 milliohm per side."
   },
   {
    "end": 60.3,
    "note": "Summary."
   }
  ]
 },
 {
  "name": "Conclusion",
  "stops": [
   {
    "end": 3.5,
    "note": "Wrap up."
   },
   {
    "end": 10.6,
    "note": "To conclude."
   },
   {
    "end": 16.8,
    "note": "Each transform is the spectral expansion of an operator whose spectrum has become continuous. And for any operator in Sturm–Liouville form, the recipe builds the transform."
   },
   {
    "end": 18.8,
    "loop": true,
    "note": "Complex analysis made the inversions possible and showed the structure: poles are eigenvalues, cuts are continuous spectrum."
   },
   {
    "end": 24.8,
    "note": "And all of it was checked."
   },
   {
    "end": 55.7,
    "note": "Section 10: every result was checked in Python with NumPy, SciPy and mpmath, by a method that does not use the formula being tested."
   },
   {
    "end": 71.7,
    "loop": true,
    "note": "Thank you. Questions. Each of us is drawn by a different transform."
   }
  ]
 }
];
