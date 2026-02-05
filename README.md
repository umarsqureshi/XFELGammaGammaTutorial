# XFEL Gamma-Gamma Collision Simulation Tutorial

This tutorial walks through simulating Higgs boson production via photon-photon collissions at a future XFEL photon collider concept using Whizard, followed by detector simulation using Delphes and basic analysis using uproot.

## Overview

We simulate the signal $\gamma \gamma \to H \to b \overline{b}$, where:
- Two photons interact via a loop (shown in the Feynman diagram below) and the Higgs is produced directly in the $s$-channel (in contrast to $e^+e^-$ where it is produced at the tree-level).

![Feynman diagrams](feynman_diagrams.png)

- The Higgs decays to a pair of bottom quarks.
- Events are showered and hadronized using Pythia6.
- Output is stored in the HepMC3 format for detector simulation.
- Preliminary analysis code (event displays, mass distributions) is provided. 

We also simulate a continuum $\gamma \gamma \to b \overline{b}$ background process. 

---

## Step 0: Clone this repo.

## Step 1: Environment Setup

First, set up the Key4HEP software stack which provides all necessary tools (Whizard, Delphes, ROOT, etc.):

```bash
source /cvmfs/sw-nightlies.hsf.org/key4hep/setup.sh
```

**What this does:**
- Loads the Key4HEP nightly build from CVMFS
- Sets up Whizard (Monte Carlo event generator)
- Sets up Delphes (fast detector simulation)
- Sets up the necessary Python libraries (uproot, matplotlib, etc.)

---

## Step 2: Generate Events with Whizard

Run Whizard with the provided steering file:

```bash
whizard AA_H_bb.sin
```

This will take a few minutes to complete.

**What this does:**

Whizard is a Monte Carlo event generator for high-energy physics similar to MadGraph, Sherpa, and Pythia which you may already be familar with. The `AA_H_bb.sin` (written in the Sindarin language, see the Whizard manual at the end of this README for more details) file configures the simulation with the following settings:

### Physics Model
- Uses the Standard Model with CKM matrix (`SM_Higgs_CKM`)
- Process: $\gamma \gamma \to H$

### Collision Parameters
- **Center-of-mass energy:** 126.97 GeV (tuned to the Higgs mass for resonant production)
- **Number of events:** 500 (feel free to play around with this).

### Higgs Properties
- **Higgs mass:** 125 GeV
- **Higgs width:** 4.03 GeV
- **Decay channel:** $H\to b\overline{b}$ (branching ratio set to 100%)

### Key Parton Shower and Hadronization Parameters
- **Shower method:** Pythia6 (one can change to Pythia8)
- **Final-state radiation:** Enabled
- **Hadronization:** Enabled (converts quarks/gluons to observable hadrons)

### Beam Configuration
- Uses beam spectrum file for realistic photon-photon luminosity spectrum
- This beam spectrum accounts for energy losses through  beam–beam and beam-laser interactions and other non-linear QED effects. It is simulated using Cain Monte Carlo.
- Both photons have +1 helicity (100% polarized)
- Beam spectrum file: `v06980.all125.scale126.97.++.gg.out`

### Output
- Format: HepMC (standard format for passing events to detector simulation)
- Output file: `AA_Hbb_ps_had_nofilter_++.hepmc`

Now, do the same for the background process:

```bash
whizard AA_bb.sin
```

The background file has additional generator level cuts of $m_\mathrm{hadrons} > 50$ GeV to supress generation in phase space that is not relevant to a $\gamma \gamma \to H$ analysis.

---

## Step 3: Detector Simulation with Delphes

After generating HepMC events, run Delphes for fast detector simulation:

```bash
DelphesHepMC3 <detector_card> AA_H_bb.root AA_Hbb_ps_had_nofilter_++.hepmc
```

For example, with the provided ILD detector card. An XCC-specific card is available too but currently it is not working with the version of Delphes provided with Key4HEP. 

```bash
DelphesHepMC3 delphes_card_ILD.tcl AA_H_bb.root AA_Hbb_ps_had_nofilter_++.hepmc
```

```bash
DelphesHepMC3 delphes_card_ILD.tcl AA_bb.root AA_bb_ps_had_allhad50_nofilter_++.hepmc
```

One thing worth mentioning is that we use the Durham algorithm for jet clustering in contrast to anti-kT, the former is more appropriate for $e^+e^-$ and $\gamma \gamma $ colliders while the latter works better for hadron colliders. See Gavin Salam's excellent tak on this more more details: https://gsalam.web.cern.ch/talks/repo/202206-FCCee-jets-2022-06-FCC-jets.pdf

 

### Output
- ROOT file containing reconstructed objects (jets, leptons, photons, MET, etc.)
- Can be analyzed using ROOT, PyROOT, or uproot (I prefer this for easy integration into ML frameworks)

---

## Step 4: Analyze the Results

- Plot the dijet mass with the provided script:

```bash
python dijet_mass.py output.root --plot
```

---


## References

- [Whizard Manual](https://whizard.hepforge.org/manual.pdf)
- [Delphes Documentation](https://cp3.irmp.ucl.ac.be/projects/delphes)
- [Key4HEP Project](https://key4hep.github.io/key4hep-doc/)
