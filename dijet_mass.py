#!/usr/bin/env python3
"""
Compute dijet invariant mass from Delphes ROOT file.

Usage:
    python dijet_mass.py <delphes_file.root> [--plot] [--output <output.png>]

Example:
    python dijet_mass.py output.root --plot --output dijet_mass.png
"""

import argparse
import numpy as np
import uproot
import awkward as ak


def compute_dijet_mass(jets):
    """
    Compute invariant mass of the two leading jets.
    
    Parameters:
        jets: Awkward array with jet PT, Eta, Phi, Mass
    
    Returns:
        Awkward array of dijet masses (one per event with >= 2 jets)
    """
    # Select events with at least 2 jets
    mask = ak.num(jets.PT) >= 2
    jets_2plus = jets[mask]
    
    jet1 = jets_2plus[:, 0]
    jet2 = jets_2plus[:, 1]
    
    # Convert to Cartesian coordinates (px, py, pz, E)
    pt1, eta1, phi1, m1 = jet1.PT, jet1.Eta, jet1.Phi, jet1.Mass
    pt2, eta2, phi2, m2 = jet2.PT, jet2.Eta, jet2.Phi, jet2.Mass
    
    # Compute 4-momenta components
    px1 = pt1 * np.cos(phi1)
    py1 = pt1 * np.sin(phi1)
    pz1 = pt1 * np.sinh(eta1)
    e1 = np.sqrt(px1**2 + py1**2 + pz1**2 + m1**2)
    
    px2 = pt2 * np.cos(phi2)
    py2 = pt2 * np.sin(phi2)
    pz2 = pt2 * np.sinh(eta2)
    e2 = np.sqrt(px2**2 + py2**2 + pz2**2 + m2**2)
    
    # Sum 4-momenta
    px_tot = px1 + px2
    py_tot = py1 + py2
    pz_tot = pz1 + pz2
    e_tot = e1 + e2
    
    # Invariant mass: m^2 = E^2 - p^2
    m_jj_squared = e_tot**2 - px_tot**2 - py_tot**2 - pz_tot**2
    m_jj = np.sqrt(np.maximum(m_jj_squared, 0))  
    
    return m_jj, mask


def main():
    parser = argparse.ArgumentParser(description="Compute dijet mass from Delphes ROOT file")
    parser.add_argument("input", help="Input Delphes ROOT file")
    parser.add_argument("--plot", action="store_true", help="Plot the dijet mass distribution")
    parser.add_argument("--output", default="dijet_mass.png", help="Output plot filename")
    parser.add_argument("--bins", type=int, default=50, help="Number of histogram bins")
    parser.add_argument("--xmin", type=float, default=0, help="Minimum x-axis value (GeV)")
    parser.add_argument("--xmax", type=float, default=200, help="Maximum x-axis value (GeV)")
    args = parser.parse_args()
    
    print(f"Reading {args.input}...")
    with uproot.open(args.input) as f:
        tree = f["Delphes"]
        
        jets = tree.arrays(["Jet.PT", "Jet.Eta", "Jet.Phi", "Jet.Mass"], library="ak")
        
        # Rename for easier access
        jets = ak.zip({
            "PT": jets["Jet.PT"],
            "Eta": jets["Jet.Eta"],
            "Phi": jets["Jet.Phi"],
            "Mass": jets["Jet.Mass"]
        })
    
    m_jj, mask = compute_dijet_mass(jets)
    m_jj_np = ak.to_numpy(m_jj)
    
    n_total = len(jets)
    n_2jets = ak.sum(mask)
    print(f"\nTotal events: {n_total}")
    print(f"Events with >= 2 jets: {n_2jets}")
    print(f"\nDijet mass statistics:")
    print(f"  Mean:   {np.mean(m_jj_np):.2f} GeV")
    print(f"  Std:    {np.std(m_jj_np):.2f} GeV")
    print(f"  Median: {np.median(m_jj_np):.2f} GeV")
    print(f"  Min:    {np.min(m_jj_np):.2f} GeV")
    print(f"  Max:    {np.max(m_jj_np):.2f} GeV")
    
    if args.plot:
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.hist(m_jj_np, bins=args.bins, range=(args.xmin, args.xmax), 
                histtype='step', linewidth=2, color='blue')
        ax.set_xlabel(r"$m_{jj}$ [GeV]", fontsize=14)
        ax.set_ylabel("Events", fontsize=14)
        ax.set_title("Dijet Invariant Mass", fontsize=16)
        ax.axvline(x=125, color='red', linestyle='--', label=r'$m_H = 125$ GeV')
        ax.legend(fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(args.output, dpi=150)
        print(f"\nPlot saved to {args.output}")
    
    return m_jj_np


if __name__ == "__main__":
    main()
