    


'''
Filename: /home/fabpi/modules/bem/src/bem/bem.py
Path: /home/fabpi/modules/bem/src/bem
Created Date: Tuesday, June 18th 2024, 11:36:59 pm
Author: Fabio Pierella

Copyright (c) 2024 DTU Wind and Energy Systems
'''



import pandas as pd
import numpy as np
import scipy.interpolate as sip
import ipdb
import logging
import pylab as plt
import seaborn as sns
from typing import Iterable
from collections.abc import Iterable as ABCIterable

RHO = 1.20
EPSILON = 1e-5
NU = 1.5e-5
W = 0.5
AC = 0.4
MAXITER = 50

def ensure_iterable(items) -> Iterable:
    ''' A simple function to make sure an object is iterable
    '''
    if not isinstance(items, ABCIterable):
        return [items]
    return items

class Angle:
    ''' A simple class containing an angle object.
    It has some nice conversion functions from deg to rad.
    '''
    def __init__(self, radians):
        self.radians = radians

    @property
    def degrees(self):
        return np.rad2deg(self.radians)

    @degrees.setter
    def degrees(self, degrees):
        self.radians = np.deg2rad(degrees)

class Airfoil(pd.DataFrame):
    ''' A class containing an airfoil data.
    It can read the airfoil data from a formatted file.
    It can plot the polar curves.
    It can also create a 2D interpolation function that can interpolate
    at the same time on a Re number axis and on an angle of attack axis
    '''
    # Define an extra metadata
    _metadata = ["name"]
    name = None
    
    @property
    def _constructor(self):
        return Airfoil
        
    @classmethod
    def read_csv(cls, *args, **kwargs):
        df = pd.read_csv(*args, **kwargs)
        ReynoldsRange = df["Re"].unique()
        
        dfResampled = pd.DataFrame()
        for Re_ in ReynoldsRange:
            dfFiltered = df.query("Re == @Re_")
            dfFiltered.drop_duplicates(subset=["Angle"], inplace=True)
            newValues = {}
            newValues["Angle"] = np.arange(-180., 180.5, 0.5)
            for quantity in ["Cl", "Cd", "Re"]:
                f = sip.interp1d(dfFiltered["Angle"], dfFiltered[quantity])
                newValues[quantity] = f(newValues["Angle"])
            
            dfResampled = pd.concat([dfResampled, pd.DataFrame(newValues)])
                       
        return cls(dfResampled)
    
    def plot_polars(self):
        ClPalette = custom_palette = sns.color_palette("flare", as_cmap=True)
        sns.scatterplot(data=self, x="Angle", y="Cl", hue="Re", palette=ClPalette)
        
        CdPalette = custom_palette = sns.color_palette("crest", as_cmap=True)
        sns.scatterplot(data=self, x="Angle", y="Cd", hue="Re", palette=CdPalette)
    
    def returnRegularInterpolator(self, Value):
        pivotTable = self.pivot_table(index="Angle",
                                     columns="Re", values=Value).values
                
        firstAxis = self["Angle"].unique()
        secondAxis = self["Re"].unique()
        return sip.RegularGridInterpolator((firstAxis, secondAxis),
                                           pivotTable,
                                           bounds_error=True)
        
    def interpolate(self, alpha, Reynolds, quantity):      
        interpolator = self.returnRegularInterpolator(quantity)
        alphaIt, ReynoldsIt = ensure_iterable(alpha), ensure_iterable(Reynolds)
        return np.array([interpolator((a_, Re_)) for a_, Re_ in zip(alphaIt, ReynoldsIt)])

class Rotor:
    ''' This class creates a rotor from a Blade object: every
    rotor is made up of a certain number of blades
    '''
    def __init__(self, radius, blade, numberOfBlades):
        self.radius = radius
        self.blade = blade
        self.numberOfBlades = numberOfBlades
        self.airfoils = {}
        self._pitchAngle = 0.
        
    @property
    def pitchAngle(self):
        return self._pitchAngle

    @pitchAngle.setter
    def pitchAngle(self, value):
        self._pitchAngle = value
        
    def frontalArea(self):
        return np.pi*self.radius**2
        
class Blade(pd.DataFrame):
    ''' In this classe, we specify how a blade looks in terms of 
    the chord distribution, twist and radial distance.
    The definition can be read from a csv file.    
    '''
    
    # Define an extra metadata
    _metadata = ["airfoils"]
    airfoils = {}
    
    @property
    def _constructor(self):
        return Blade    
    
    def addAirfoil(self, airfoil):
        self.airfoils[airfoil.name] = airfoil    

    @classmethod
    def read_csv(cls, *args, **kwargs):
        df = pd.read_csv(*args, **kwargs)
        return cls(df)
    
    def getAirfoilFromQueryName(self, airfoilQueryName):
        for airfoil_ in self.airfoils:
            if airfoil_.name == airfoilQueryName:
                return airfoil_

class operationalPoint(dict):
    """ Dictionary: operational point of the turbine
    required keys
    V0 : free wind
    TSR: tip speed ratio
    """
    pass

class BEM:
    ''' A class to solve for the inductions.
    See the recipe in "Wind turbine Aerodynamics" by Martin Hansen.
    (Chapter 6)
    '''
    def __init__(self, rotor, operationalPoint):
        self.rotor = rotor
        self.operationalPoint = operationalPoint
        self.results = dict()
        self.convergencyErrors = {}
        
        self.convergencyErrors["aa"] = {}
        self.convergencyErrors["aa"]["r"] = rotor.blade["r"]
        self.convergencyErrors["aa"][0] = np.ones_like(rotor.blade["r"])
        
        self.convergencyErrors["at"] = {}
        self.convergencyErrors["at"]["r"] = rotor.blade["r"]
        self.convergencyErrors["at"][0] = np.ones_like(rotor.blade["r"])

    def calculateInductions(self):
        # Geometrical quantitites
        R = self.rotor.radius
        deltaR = self.rotor.radius - self.rotor.blade["r"].values[-1]
        r = self.rotor.blade["r"].values + deltaR
        c = self.rotor.blade["chord"].values
        B = self.rotor.numberOfBlades
        
        twistAngle, pitchAngle, attackAngle = Angle(0.), Angle(0.), Angle(0.)
        
        twistAngle.degrees = self.rotor.blade["teta"].values
        pitchAngle.degrees = self.rotor.pitchAngle
        
        # Flow conditions
        V0 = self.operationalPoint["V0"]
        tipSpeedRatio = self.operationalPoint["TSR"]
        omega = tipSpeedRatio * V0 / R
        self.operationalPoint["omega"] = omega
        
        Vblade = omega*r
        self.operationalPoint["Vblade"] = Vblade
        
        
        #Initialize the values of aa and at
        aa, at = np.zeros_like(r), np.zeros_like(r)               
        aaPrev, atPrev =aa.copy(), at.copy()
               
        iterationCounter = 0        
        while (self.checkIfGlobalErrorsWithinTolerance(iterationCounter) or iterationCounter == 0):        
                               
            # Step 0: Calculate the initial value for the next iteration!
            # The value W is a "relaxation factor": it blends the value for the 
            # new iteration with some of the old iteration to make convergence smoother.
            aa=W*aa+(1-W)*aaPrev
            at=W*at+(1-W)*atPrev
            
            # Step 1: initialize the a, a' to the values from previous iterateion
            aaPrev=aa
            atPrev=at 
        
            # Step 1a: calculate the local Reynolds number
            Vrel = np.sqrt((Vblade*(1+at))**2+(V0*(1-aa))**2)
            Re_l = Vrel*c/NU
            
            # Step 1b: limit Reynolds to the available range
            Re_l_capped = Re_l.copy()
            # Loop over all the blade sections
            for i_, localReynolds in enumerate(Re_l):
                currentAirfoil = self.rotor.blade["airfoil"][i_]
                
                # See which ranges of Reynolds number we have in the polars data
                airfoilReynoldsRange = self.rotor.blade.airfoils[currentAirfoil]["Re"].unique()
                
                # Find max and min available Re number from polar data
                Re_min, Re_max = airfoilReynoldsRange.min(), airfoilReynoldsRange.max()
                Re_min = 20.0e3
                # Limit the local Re number to those min and max
                if localReynolds < Re_min:
                    Re_l_capped[i_] = Re_min
                    logging.warning(f"Lower Re limit reached at TSR={tipSpeedRatio:.1f}. Capping local Reynolds number at {Re_min} at r={r[i_]:.2f}[m]")
                if localReynolds >= Re_max:
                    Re_l_capped[i_] = Re_max
                    logging.warning(f"Upper Re limit reached at TSR={tipSpeedRatio:.1f}. Capping local Reynolds number at {Re_max} at r={r[i_]:.2f}[m]")
            
            # # Step 2: Calculate the flowAngle Phi from equation 6.7
            flowAngle = Angle(np.arctan2((1-aa)*V0,((1+at)*omega*r)))
            
            # If tip loss correction:
            # compute tip  loss factors, see eq. 6.33, 6.34
            f=np.divide(np.multiply(B/2,(R-r)),
                        np.multiply(r,np.sin(flowAngle.radians)))
            F=np.multiply(2/np.pi,np.arccos(np.exp(-f)))
            
            # Step 3: compute alfa from Eq 6.6
            attackAngle.radians = flowAngle.radians - twistAngle.radians - pitchAngle.radians
            
            attackAngle.radians = np.clip(attackAngle.radians, np.deg2rad(1), np.deg2rad(60))

            # Re_l_capped = 40.0e3*np.ones_like(Re_l_capped)
            
            # Initialize an empty array
            Cl, Cd = np.zeros_like(Re_l_capped), np.zeros_like(Re_l_capped)

            # Step 4: find Cl and Cd from table look up.
            # Loop over all airfoils and interpolate Cl at the correct angle of attack            
            for i_, localReynolds in enumerate(Re_l_capped):
                currentAirfoil = self.rotor.blade["airfoil"][i_]
                ClInterpolated = self.rotor.blade.airfoils[currentAirfoil].interpolate(attackAngle.degrees[i_], Re_l_capped[i_], "Cl")
                CdInterpolated = self.rotor.blade.airfoils[currentAirfoil].interpolate(attackAngle.degrees[i_], Re_l_capped[i_], "Cd")
                
                Cl[i_], Cd[i_] = ClInterpolated, CdInterpolated
                
            # Step 5: compute Cn and Ct from eq. 6.12 and 6.13
            Cn = np.add(np.multiply(Cl,np.cos(flowAngle.radians)) , np.multiply(Cd,np.sin(flowAngle.radians)))
            Ct = Cl*np.sin(flowAngle.radians) - Cd*np.cos(flowAngle.radians)
            
            # Calculate rotor solidity, eq. 6.18
            sigma=np.divide(np.multiply(c,B),(2*np.multiply(np.pi,r)))
        
            # Step 6: calculate rotor inductions, eq. 6.23 and 6.24
            # If tip loss correction: use 6.35, 6.36  instead    
            aa_normal = 1 / (4 * F * (np.sin(flowAngle.radians))**2 / (sigma * Cn) + 1)

            # If Glauert correction: use 6.42
            K = 4 * F * np.sin(flowAngle.radians)**2 / (sigma * Cn)
            aa_corrected = 1/2 * (2 + K * (1 - 2 * AC) - np.sqrt((K * (1 - 2 * AC) + 2)**2 + 4 * (K * AC**2 - 1)))

            aa = aa_normal 
            aa[aa>=AC] = aa_corrected[aa>=AC]
            aa[aa<AC] = aa_normal[aa<AC]

            # Compute tangential induction with 6.24
            # If tip loss factor: use 6.36
            at = 1 / (4 * F * np.sin(flowAngle.radians) * np.cos(flowAngle.radians) / (sigma * Ct) - 1)
            
            # A small workaround when axial induction a is too close to 1...
            aa[np.isclose(aa,1.)] += 1e-6

            # Check if iteration number is above the MAXITER
            iterationCounter += 1            
            if self.checkIterationNumber(iterationCounter):
                break
            
            # Step 7: Compute errors with respect to previous iteration
            E_aa, E_at = aa - aaPrev, at- atPrev
            self.storeErrors(E_aa, E_at, iterationCounter)
                        
            # Check if there is any NaN in the solution
            self.checkIfNaN(iterationCounter)            
                                        
        self.results["attackAngle"] = attackAngle
        self.results["flowAngle"] = flowAngle
        self.results["axialInduction"] = aa
        self.results["tangentialInduction"] = at
        self.results["Re_l"] = Re_l
        self.results["Vrel"] = Vrel
        self.results["Cl"] = Cl
        self.results["Cd"] = Cd
        self.results["r"] = r
        
    def plotAngleOfAttack(self):
        if "attackAngle" not in self.results or "r" not in self.results:
            raise ValueError("Induction calculations must be performed before plotting.")
    
        r = self.results["r"]  # Blade radius values
        alpha = self.results["attackAngle"].degrees  # Angle of attack in degrees
        
        plt.figure(figsize=(8, 6))
        plt.plot(r, alpha, marker="o", label="Angle of Attack")
        plt.xlabel("Blade Radius (m)")
        plt.ylabel("Angle of Attack (degrees)")
        plt.title("Angle of Attack vs. Blade Radius")
        plt.grid(True)
        plt.legend()
        plt.show()  
    
    def saveAngleOfAttackData(self, filename="angle_of_attack.csv"):
    
        if "attackAngle" not in self.results or "r" not in self.results:
            raise ValueError("Induction calculations must be performed before saving data.")
    
        # Prepare data for saving
        r = self.results["r"]  # Blade radius values
        alpha = self.results["attackAngle"].degrees  # Angle of attack in degrees
    
    # Create a DataFrame
        data = pd.DataFrame({
        "Blade Radius (m)": r,
        "Angle of Attack (degrees)": alpha
        })
    
    # Save to CSV
        data.to_csv(filename, index=False)
        print(f"Angle of attack data saved to '{filename}'")
    
    def plotFlowAngle(self):
    
        if "flowAngle" not in self.results or "r" not in self.results:
            raise ValueError("Induction calculations must be performed before plotting.")
    
        r = self.results["r"]  # Blade radius values
        phi = self.results["flowAngle"].degrees  # Flow angle in degrees
    
        plt.figure(figsize=(8, 6))
        plt.plot(r, phi, marker="o", label="Flow Angle")
        plt.xlabel("Blade Radius (m)")
        plt.ylabel("Flow Angle (degrees)")
        plt.title("Flow Angle vs. Blade Radius")
        plt.grid(True)
        plt.legend()
        plt.show()

    def saveFlowAngleData(self, filename="flow_angle.csv"):
    
        if "flowAngle" not in self.results or "r" not in self.results:
            raise ValueError("Induction calculations must be performed before saving data.")
    
    # Prepare data for saving
        r = self.results["r"]  # Blade radius values
        phi = self.results["flowAngle"].degrees  # Flow angle in degrees
        
    # Create a DataFrame
        data = pd.DataFrame({
        "Blade Radius (m)": r,
        "Flow Angle (degrees)": phi
        })
    
    # Save to CSV
        data.to_csv(filename, index=False)
        print(f"Flow angle data saved to '{filename}'")

    def plotClCd(self):

                  
        if "Cl" not in self.results or "Cd" not in self.results:
            raise ValueError("Induction calculations must be performed before plotting Cl/Cd.")

        Cl = self.results["Cl"]
        Cd = self.results["Cd"]
        alpha = self.results["attackAngle"].degrees  # Angle of attack in degrees

        ClCd  = np.divide(Cl, Cd, out=np.zeros_like(Cl), where=Cd > 1e-6)

        print("angle of attack:", alpha)
        print("Cl/Cd:", ClCd)
        
        plt.figure(figsize=(8, 6))
        plt.plot(alpha, ClCd, marker="o", label="$C_l / C_d$ vs Angle of Attack")
        plt.xlabel("Angle of Attack (degrees)")
        plt.ylabel("$C_l / C_d$")
        plt.title("Lift-to-Drag Ratio vs Angle of Attack")
        plt.grid(True)
        plt.legend()
        plt.show()
        
    
    
    def calculateForces(self):
        
        V0 = self.operationalPoint["V0"]
        Vrel = V0*(1- self.results["axialInduction"]) / np.sin(self.results["flowAngle"].radians)
        phi = self.results["flowAngle"].radians
        r = self.rotor.blade["r"]
        B = self.rotor.numberOfBlades
        
        L = 0.5*RHO*Vrel**2*self.rotor.blade["chord"]*self.results["Cl"]
        D = 0.5*RHO*Vrel**2*self.rotor.blade["chord"]*self.results["Cd"]
        
        pn = L*np.cos(phi) + D*np.sin(phi)
        pt = L*np.sin(phi) - D*np.cos(phi)
        
        T = np.trapz(pn, self.results["r"])*B
        M = np.trapz(pt*r, self.results["r"])*B
        
        P = M * self.operationalPoint["omega"]
        
        self.results["T"] = T
        self.results["M"] = M
        self.results["P"] = M
        
        self.results["Ct"] = T/(0.5*RHO*self.rotor.frontalArea() * V0**2)
        self.results["Cq"] = M/(0.5*RHO*self.rotor.frontalArea() * V0**2 * self.rotor.radius)
        self.results["Cp"] = P/(0.5*RHO*self.rotor.frontalArea() * V0**3)
    
    def checkIterationNumber(self, iterationCounter):
        if iterationCounter > MAXITER:
            opPoint = self.operationalPoint["TSR"]
            logging.warning(f"The induction calculations are having trouble to converge at TSR={opPoint:.1f}")
            return True
            
    def checkIfNaN(self, iterationCounter):
        # Check if the last iteration contained NaN at any of the blade sections
        if (np.isnan(self.convergencyErrors["aa"][iterationCounter].any()) or np.isnan(self.convergencyErrors["at"][iterationCounter].any())):
            opPoint = self.operationalPoint["TSR"]
            raise ValueError(f"NaN at TSR={opPoint:.1f}")
       
    def storeErrors(self, E_aa, E_at, iterationCounter):
        self.convergencyErrors["aa"][iterationCounter] = E_aa
        self.convergencyErrors["at"][iterationCounter] = E_at
        
    def checkIfGlobalErrorsWithinTolerance(self, iterationCounter):
        E_aa_global = np.linalg.norm(self.convergencyErrors["aa"][iterationCounter])
        E_at_global = np.linalg.norm(self.convergencyErrors["at"][iterationCounter])

        # Return TRUE if any of the two global errors are above tolerance
        return ((E_aa_global>EPSILON) or (E_at_global>EPSILON))

    def plotConvergency(self):
        
        df = pd.DataFrame(self.convergencyErrors["aa"])
        df = df.set_index("r")
        df.plot(logy=True)
        plt.title("Axial induction convergence")
        
        df = pd.DataFrame(self.convergencyErrors["at"])
        df = df.set_index("r")
        df.plot(logy=True)
        plt.title("Tangential induction convergence")
        
    