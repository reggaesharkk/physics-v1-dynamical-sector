module
public import ShardedSimplicity
public import CenterBlock0000
public import CenterBlock0050
public import CenterBlock0100
public import CenterBlock0150
public import CenterBlock0200
public import CenterBlock0250
public import CenterBlock0300
public import CenterBlock0350
public import CenterBlock0400
public import CenterBlock0450
public import CenterBlock0500
public import CenterBlock0550
public import CenterBlock0600
public import CenterBlock0650
public import CenterBlock0700
public import CenterBlock0750
public import CenterBlock0800
public import CenterBlock0850
public import CenterBlock0900
public import CenterBlock0950
public import CenterBlock1000
public import CenterBlock1050
public import CenterBlock1100
public import CenterBlock1150
public import CenterBlock1200
public import CenterBlock1250
public import CenterBlock1300
public import CenterBlock1350
public import CenterBlock1400
public import CenterBlock1450
public import CenterBlock1500
public import CenterBlock1550
public import CenterBlock1600
public import CenterBlock1650
public import CenterBlock1700
public import CenterBlock1750
public import CenterBlock1800
public import CenterBlock1850
public import CenterBlock1900
public import CenterBlock1950
public import CenterBlock2000
public import CenterBlock2050
public import CenterBlock2100
public import CenterBlock2150
public import CenterBlock2200
public import CenterBlock2250
public import CenterBlock2300
public import CenterBlock2350

@[expose] public section


/-! Concrete affine frames, joins and endpoint identities. -/
namespace FloquetConcreteLedger
open FloquetBridge FloquetV45 FloquetReturnData
noncomputable section
set_option maxHeartbeats 20000000

def frames (b : ℕ) : ℕ → LedgerFrame :=
  ([FloquetReturnData.Block0000.frames, FloquetReturnData.Block0050.frames, FloquetReturnData.Block0100.frames, FloquetReturnData.Block0150.frames, FloquetReturnData.Block0200.frames, FloquetReturnData.Block0250.frames, FloquetReturnData.Block0300.frames, FloquetReturnData.Block0350.frames, FloquetReturnData.Block0400.frames, FloquetReturnData.Block0450.frames, FloquetReturnData.Block0500.frames, FloquetReturnData.Block0550.frames, FloquetReturnData.Block0600.frames, FloquetReturnData.Block0650.frames, FloquetReturnData.Block0700.frames, FloquetReturnData.Block0750.frames, FloquetReturnData.Block0800.frames, FloquetReturnData.Block0850.frames, FloquetReturnData.Block0900.frames, FloquetReturnData.Block0950.frames, FloquetReturnData.Block1000.frames, FloquetReturnData.Block1050.frames, FloquetReturnData.Block1100.frames, FloquetReturnData.Block1150.frames, FloquetReturnData.Block1200.frames, FloquetReturnData.Block1250.frames, FloquetReturnData.Block1300.frames, FloquetReturnData.Block1350.frames, FloquetReturnData.Block1400.frames, FloquetReturnData.Block1450.frames, FloquetReturnData.Block1500.frames, FloquetReturnData.Block1550.frames, FloquetReturnData.Block1600.frames, FloquetReturnData.Block1650.frames, FloquetReturnData.Block1700.frames, FloquetReturnData.Block1750.frames, FloquetReturnData.Block1800.frames, FloquetReturnData.Block1850.frames, FloquetReturnData.Block1900.frames, FloquetReturnData.Block1950.frames, FloquetReturnData.Block2000.frames, FloquetReturnData.Block2050.frames, FloquetReturnData.Block2100.frames, FloquetReturnData.Block2150.frames, FloquetReturnData.Block2200.frames, FloquetReturnData.Block2250.frames, FloquetReturnData.Block2300.frames, FloquetReturnData.Block2350.frames] : List (ℕ → LedgerFrame))[b]?.getD FloquetReturnData.Block0000.frames

def steps (b : ℕ) : ℕ → LedgerStep :=
  ([FloquetReturnData.Block0000.steps, FloquetReturnData.Block0050.steps, FloquetReturnData.Block0100.steps, FloquetReturnData.Block0150.steps, FloquetReturnData.Block0200.steps, FloquetReturnData.Block0250.steps, FloquetReturnData.Block0300.steps, FloquetReturnData.Block0350.steps, FloquetReturnData.Block0400.steps, FloquetReturnData.Block0450.steps, FloquetReturnData.Block0500.steps, FloquetReturnData.Block0550.steps, FloquetReturnData.Block0600.steps, FloquetReturnData.Block0650.steps, FloquetReturnData.Block0700.steps, FloquetReturnData.Block0750.steps, FloquetReturnData.Block0800.steps, FloquetReturnData.Block0850.steps, FloquetReturnData.Block0900.steps, FloquetReturnData.Block0950.steps, FloquetReturnData.Block1000.steps, FloquetReturnData.Block1050.steps, FloquetReturnData.Block1100.steps, FloquetReturnData.Block1150.steps, FloquetReturnData.Block1200.steps, FloquetReturnData.Block1250.steps, FloquetReturnData.Block1300.steps, FloquetReturnData.Block1350.steps, FloquetReturnData.Block1400.steps, FloquetReturnData.Block1450.steps, FloquetReturnData.Block1500.steps, FloquetReturnData.Block1550.steps, FloquetReturnData.Block1600.steps, FloquetReturnData.Block1650.steps, FloquetReturnData.Block1700.steps, FloquetReturnData.Block1750.steps, FloquetReturnData.Block1800.steps, FloquetReturnData.Block1850.steps, FloquetReturnData.Block1900.steps, FloquetReturnData.Block1950.steps, FloquetReturnData.Block2000.steps, FloquetReturnData.Block2050.steps, FloquetReturnData.Block2100.steps, FloquetReturnData.Block2150.steps, FloquetReturnData.Block2200.steps, FloquetReturnData.Block2250.steps, FloquetReturnData.Block2300.steps, FloquetReturnData.Block2350.steps] : List (ℕ → LedgerStep))[b]?.getD FloquetReturnData.Block0000.steps

def centers (b : ℕ) : ℕ → State :=
  ([FloquetReturnData.Block0000.centers, FloquetReturnData.Block0050.centers, FloquetReturnData.Block0100.centers, FloquetReturnData.Block0150.centers, FloquetReturnData.Block0200.centers, FloquetReturnData.Block0250.centers, FloquetReturnData.Block0300.centers, FloquetReturnData.Block0350.centers, FloquetReturnData.Block0400.centers, FloquetReturnData.Block0450.centers, FloquetReturnData.Block0500.centers, FloquetReturnData.Block0550.centers, FloquetReturnData.Block0600.centers, FloquetReturnData.Block0650.centers, FloquetReturnData.Block0700.centers, FloquetReturnData.Block0750.centers, FloquetReturnData.Block0800.centers, FloquetReturnData.Block0850.centers, FloquetReturnData.Block0900.centers, FloquetReturnData.Block0950.centers, FloquetReturnData.Block1000.centers, FloquetReturnData.Block1050.centers, FloquetReturnData.Block1100.centers, FloquetReturnData.Block1150.centers, FloquetReturnData.Block1200.centers, FloquetReturnData.Block1250.centers, FloquetReturnData.Block1300.centers, FloquetReturnData.Block1350.centers, FloquetReturnData.Block1400.centers, FloquetReturnData.Block1450.centers, FloquetReturnData.Block1500.centers, FloquetReturnData.Block1550.centers, FloquetReturnData.Block1600.centers, FloquetReturnData.Block1650.centers, FloquetReturnData.Block1700.centers, FloquetReturnData.Block1750.centers, FloquetReturnData.Block1800.centers, FloquetReturnData.Block1850.centers, FloquetReturnData.Block1900.centers, FloquetReturnData.Block1950.centers, FloquetReturnData.Block2000.centers, FloquetReturnData.Block2050.centers, FloquetReturnData.Block2100.centers, FloquetReturnData.Block2150.centers, FloquetReturnData.Block2200.centers, FloquetReturnData.Block2250.centers, FloquetReturnData.Block2300.centers, FloquetReturnData.Block2350.centers] : List (ℕ → State))[b]?.getD FloquetReturnData.Block0000.centers

private theorem join_00 : FloquetReturnData.Block0000.frames 50 = FloquetReturnData.Block0050.frames 0 := by rfl
private theorem join_01 : FloquetReturnData.Block0050.frames 50 = FloquetReturnData.Block0100.frames 0 := by rfl
private theorem join_02 : FloquetReturnData.Block0100.frames 50 = FloquetReturnData.Block0150.frames 0 := by rfl
private theorem join_03 : FloquetReturnData.Block0150.frames 50 = FloquetReturnData.Block0200.frames 0 := by rfl
private theorem join_04 : FloquetReturnData.Block0200.frames 50 = FloquetReturnData.Block0250.frames 0 := by rfl
private theorem join_05 : FloquetReturnData.Block0250.frames 50 = FloquetReturnData.Block0300.frames 0 := by rfl
private theorem join_06 : FloquetReturnData.Block0300.frames 50 = FloquetReturnData.Block0350.frames 0 := by rfl
private theorem join_07 : FloquetReturnData.Block0350.frames 50 = FloquetReturnData.Block0400.frames 0 := by rfl
private theorem join_08 : FloquetReturnData.Block0400.frames 50 = FloquetReturnData.Block0450.frames 0 := by rfl
private theorem join_09 : FloquetReturnData.Block0450.frames 50 = FloquetReturnData.Block0500.frames 0 := by rfl
private theorem join_10 : FloquetReturnData.Block0500.frames 50 = FloquetReturnData.Block0550.frames 0 := by rfl
private theorem join_11 : FloquetReturnData.Block0550.frames 50 = FloquetReturnData.Block0600.frames 0 := by rfl
private theorem join_12 : FloquetReturnData.Block0600.frames 50 = FloquetReturnData.Block0650.frames 0 := by rfl
private theorem join_13 : FloquetReturnData.Block0650.frames 50 = FloquetReturnData.Block0700.frames 0 := by rfl
private theorem join_14 : FloquetReturnData.Block0700.frames 50 = FloquetReturnData.Block0750.frames 0 := by rfl
private theorem join_15 : FloquetReturnData.Block0750.frames 50 = FloquetReturnData.Block0800.frames 0 := by rfl
private theorem join_16 : FloquetReturnData.Block0800.frames 50 = FloquetReturnData.Block0850.frames 0 := by rfl
private theorem join_17 : FloquetReturnData.Block0850.frames 50 = FloquetReturnData.Block0900.frames 0 := by rfl
private theorem join_18 : FloquetReturnData.Block0900.frames 50 = FloquetReturnData.Block0950.frames 0 := by rfl
private theorem join_19 : FloquetReturnData.Block0950.frames 50 = FloquetReturnData.Block1000.frames 0 := by rfl
private theorem join_20 : FloquetReturnData.Block1000.frames 50 = FloquetReturnData.Block1050.frames 0 := by rfl
private theorem join_21 : FloquetReturnData.Block1050.frames 50 = FloquetReturnData.Block1100.frames 0 := by rfl
private theorem join_22 : FloquetReturnData.Block1100.frames 50 = FloquetReturnData.Block1150.frames 0 := by rfl
private theorem join_23 : FloquetReturnData.Block1150.frames 50 = FloquetReturnData.Block1200.frames 0 := by rfl
private theorem join_24 : FloquetReturnData.Block1200.frames 50 = FloquetReturnData.Block1250.frames 0 := by rfl
private theorem join_25 : FloquetReturnData.Block1250.frames 50 = FloquetReturnData.Block1300.frames 0 := by rfl
private theorem join_26 : FloquetReturnData.Block1300.frames 50 = FloquetReturnData.Block1350.frames 0 := by rfl
private theorem join_27 : FloquetReturnData.Block1350.frames 50 = FloquetReturnData.Block1400.frames 0 := by rfl
private theorem join_28 : FloquetReturnData.Block1400.frames 50 = FloquetReturnData.Block1450.frames 0 := by rfl
private theorem join_29 : FloquetReturnData.Block1450.frames 50 = FloquetReturnData.Block1500.frames 0 := by rfl
private theorem join_30 : FloquetReturnData.Block1500.frames 50 = FloquetReturnData.Block1550.frames 0 := by rfl
private theorem join_31 : FloquetReturnData.Block1550.frames 50 = FloquetReturnData.Block1600.frames 0 := by rfl
private theorem join_32 : FloquetReturnData.Block1600.frames 50 = FloquetReturnData.Block1650.frames 0 := by rfl
private theorem join_33 : FloquetReturnData.Block1650.frames 50 = FloquetReturnData.Block1700.frames 0 := by rfl
private theorem join_34 : FloquetReturnData.Block1700.frames 50 = FloquetReturnData.Block1750.frames 0 := by rfl
private theorem join_35 : FloquetReturnData.Block1750.frames 50 = FloquetReturnData.Block1800.frames 0 := by rfl
private theorem join_36 : FloquetReturnData.Block1800.frames 50 = FloquetReturnData.Block1850.frames 0 := by rfl
private theorem join_37 : FloquetReturnData.Block1850.frames 50 = FloquetReturnData.Block1900.frames 0 := by rfl
private theorem join_38 : FloquetReturnData.Block1900.frames 50 = FloquetReturnData.Block1950.frames 0 := by rfl
private theorem join_39 : FloquetReturnData.Block1950.frames 50 = FloquetReturnData.Block2000.frames 0 := by rfl
private theorem join_40 : FloquetReturnData.Block2000.frames 50 = FloquetReturnData.Block2050.frames 0 := by rfl
private theorem join_41 : FloquetReturnData.Block2050.frames 50 = FloquetReturnData.Block2100.frames 0 := by rfl
private theorem join_42 : FloquetReturnData.Block2100.frames 50 = FloquetReturnData.Block2150.frames 0 := by rfl
private theorem join_43 : FloquetReturnData.Block2150.frames 50 = FloquetReturnData.Block2200.frames 0 := by rfl
private theorem join_44 : FloquetReturnData.Block2200.frames 50 = FloquetReturnData.Block2250.frames 0 := by rfl
private theorem join_45 : FloquetReturnData.Block2250.frames 50 = FloquetReturnData.Block2300.frames 0 := by rfl
private theorem join_46 : FloquetReturnData.Block2300.frames 50 = FloquetReturnData.Block2350.frames 0 := by rfl

theorem joins : ∀ b < 47, frames b 50 = frames (b+1) 0 := by
  intro b hb
  interval_cases b
  · exact join_00
  · exact join_01
  · exact join_02
  · exact join_03
  · exact join_04
  · exact join_05
  · exact join_06
  · exact join_07
  · exact join_08
  · exact join_09
  · exact join_10
  · exact join_11
  · exact join_12
  · exact join_13
  · exact join_14
  · exact join_15
  · exact join_16
  · exact join_17
  · exact join_18
  · exact join_19
  · exact join_20
  · exact join_21
  · exact join_22
  · exact join_23
  · exact join_24
  · exact join_25
  · exact join_26
  · exact join_27
  · exact join_28
  · exact join_29
  · exact join_30
  · exact join_31
  · exact join_32
  · exact join_33
  · exact join_34
  · exact join_35
  · exact join_36
  · exact join_37
  · exact join_38
  · exact join_39
  · exact join_40
  · exact join_41
  · exact join_42
  · exact join_43
  · exact join_44
  · exact join_45
  · exact join_46

def last : LedgerFrame := FloquetReturnData.Block2350.frames 50
def lastCenter : State := pointCenter last.C
theorem finish : frames 47 50 = last := rfl
theorem last_rel : VecRel last.C (stateList lastCenter) := by
  exact (center_check_sound (C := last.C) (X := last.C) (by decide +kernel)).1

theorem checks : ∀ b < 48, ∀ i < 50, frameCheck sectionOffsets (frames b i) (steps b i) (frames b (i+1)) := by
  intro b hb
  interval_cases b
  · exact FloquetReturnData.Block0000.checks
  · exact FloquetReturnData.Block0050.checks
  · exact FloquetReturnData.Block0100.checks
  · exact FloquetReturnData.Block0150.checks
  · exact FloquetReturnData.Block0200.checks
  · exact FloquetReturnData.Block0250.checks
  · exact FloquetReturnData.Block0300.checks
  · exact FloquetReturnData.Block0350.checks
  · exact FloquetReturnData.Block0400.checks
  · exact FloquetReturnData.Block0450.checks
  · exact FloquetReturnData.Block0500.checks
  · exact FloquetReturnData.Block0550.checks
  · exact FloquetReturnData.Block0600.checks
  · exact FloquetReturnData.Block0650.checks
  · exact FloquetReturnData.Block0700.checks
  · exact FloquetReturnData.Block0750.checks
  · exact FloquetReturnData.Block0800.checks
  · exact FloquetReturnData.Block0850.checks
  · exact FloquetReturnData.Block0900.checks
  · exact FloquetReturnData.Block0950.checks
  · exact FloquetReturnData.Block1000.checks
  · exact FloquetReturnData.Block1050.checks
  · exact FloquetReturnData.Block1100.checks
  · exact FloquetReturnData.Block1150.checks
  · exact FloquetReturnData.Block1200.checks
  · exact FloquetReturnData.Block1250.checks
  · exact FloquetReturnData.Block1300.checks
  · exact FloquetReturnData.Block1350.checks
  · exact FloquetReturnData.Block1400.checks
  · exact FloquetReturnData.Block1450.checks
  · exact FloquetReturnData.Block1500.checks
  · exact FloquetReturnData.Block1550.checks
  · exact FloquetReturnData.Block1600.checks
  · exact FloquetReturnData.Block1650.checks
  · exact FloquetReturnData.Block1700.checks
  · exact FloquetReturnData.Block1750.checks
  · exact FloquetReturnData.Block1800.checks
  · exact FloquetReturnData.Block1850.checks
  · exact FloquetReturnData.Block1900.checks
  · exact FloquetReturnData.Block1950.checks
  · exact FloquetReturnData.Block2000.checks
  · exact FloquetReturnData.Block2050.checks
  · exact FloquetReturnData.Block2100.checks
  · exact FloquetReturnData.Block2150.checks
  · exact FloquetReturnData.Block2200.checks
  · exact FloquetReturnData.Block2250.checks
  · exact FloquetReturnData.Block2300.checks
  · exact FloquetReturnData.Block2350.checks

theorem center_rel : ∀ b < 48, ∀ i < 50, VecRel (frames b i).C (stateList (centers b i)) := by
  intro b hb
  interval_cases b
  · exact FloquetReturnData.Block0000.center_rel
  · exact FloquetReturnData.Block0050.center_rel
  · exact FloquetReturnData.Block0100.center_rel
  · exact FloquetReturnData.Block0150.center_rel
  · exact FloquetReturnData.Block0200.center_rel
  · exact FloquetReturnData.Block0250.center_rel
  · exact FloquetReturnData.Block0300.center_rel
  · exact FloquetReturnData.Block0350.center_rel
  · exact FloquetReturnData.Block0400.center_rel
  · exact FloquetReturnData.Block0450.center_rel
  · exact FloquetReturnData.Block0500.center_rel
  · exact FloquetReturnData.Block0550.center_rel
  · exact FloquetReturnData.Block0600.center_rel
  · exact FloquetReturnData.Block0650.center_rel
  · exact FloquetReturnData.Block0700.center_rel
  · exact FloquetReturnData.Block0750.center_rel
  · exact FloquetReturnData.Block0800.center_rel
  · exact FloquetReturnData.Block0850.center_rel
  · exact FloquetReturnData.Block0900.center_rel
  · exact FloquetReturnData.Block0950.center_rel
  · exact FloquetReturnData.Block1000.center_rel
  · exact FloquetReturnData.Block1050.center_rel
  · exact FloquetReturnData.Block1100.center_rel
  · exact FloquetReturnData.Block1150.center_rel
  · exact FloquetReturnData.Block1200.center_rel
  · exact FloquetReturnData.Block1250.center_rel
  · exact FloquetReturnData.Block1300.center_rel
  · exact FloquetReturnData.Block1350.center_rel
  · exact FloquetReturnData.Block1400.center_rel
  · exact FloquetReturnData.Block1450.center_rel
  · exact FloquetReturnData.Block1500.center_rel
  · exact FloquetReturnData.Block1550.center_rel
  · exact FloquetReturnData.Block1600.center_rel
  · exact FloquetReturnData.Block1650.center_rel
  · exact FloquetReturnData.Block1700.center_rel
  · exact FloquetReturnData.Block1750.center_rel
  · exact FloquetReturnData.Block1800.center_rel
  · exact FloquetReturnData.Block1850.center_rel
  · exact FloquetReturnData.Block1900.center_rel
  · exact FloquetReturnData.Block1950.center_rel
  · exact FloquetReturnData.Block2000.center_rel
  · exact FloquetReturnData.Block2050.center_rel
  · exact FloquetReturnData.Block2100.center_rel
  · exact FloquetReturnData.Block2150.center_rel
  · exact FloquetReturnData.Block2200.center_rel
  · exact FloquetReturnData.Block2250.center_rel
  · exact FloquetReturnData.Block2300.center_rel
  · exact FloquetReturnData.Block2350.center_rel

theorem inside : ∀ b < 48, ∀ i < 50, centers b i ∈ stateBox (steps b i).X := by
  intro b hb
  interval_cases b
  · exact FloquetReturnData.Block0000.inside
  · exact FloquetReturnData.Block0050.inside
  · exact FloquetReturnData.Block0100.inside
  · exact FloquetReturnData.Block0150.inside
  · exact FloquetReturnData.Block0200.inside
  · exact FloquetReturnData.Block0250.inside
  · exact FloquetReturnData.Block0300.inside
  · exact FloquetReturnData.Block0350.inside
  · exact FloquetReturnData.Block0400.inside
  · exact FloquetReturnData.Block0450.inside
  · exact FloquetReturnData.Block0500.inside
  · exact FloquetReturnData.Block0550.inside
  · exact FloquetReturnData.Block0600.inside
  · exact FloquetReturnData.Block0650.inside
  · exact FloquetReturnData.Block0700.inside
  · exact FloquetReturnData.Block0750.inside
  · exact FloquetReturnData.Block0800.inside
  · exact FloquetReturnData.Block0850.inside
  · exact FloquetReturnData.Block0900.inside
  · exact FloquetReturnData.Block0950.inside
  · exact FloquetReturnData.Block1000.inside
  · exact FloquetReturnData.Block1050.inside
  · exact FloquetReturnData.Block1100.inside
  · exact FloquetReturnData.Block1150.inside
  · exact FloquetReturnData.Block1200.inside
  · exact FloquetReturnData.Block1250.inside
  · exact FloquetReturnData.Block1300.inside
  · exact FloquetReturnData.Block1350.inside
  · exact FloquetReturnData.Block1400.inside
  · exact FloquetReturnData.Block1450.inside
  · exact FloquetReturnData.Block1500.inside
  · exact FloquetReturnData.Block1550.inside
  · exact FloquetReturnData.Block1600.inside
  · exact FloquetReturnData.Block1650.inside
  · exact FloquetReturnData.Block1700.inside
  · exact FloquetReturnData.Block1750.inside
  · exact FloquetReturnData.Block1800.inside
  · exact FloquetReturnData.Block1850.inside
  · exact FloquetReturnData.Block1900.inside
  · exact FloquetReturnData.Block1950.inside
  · exact FloquetReturnData.Block2000.inside
  · exact FloquetReturnData.Block2050.inside
  · exact FloquetReturnData.Block2100.inside
  · exact FloquetReturnData.Block2150.inside
  · exact FloquetReturnData.Block2200.inside
  · exact FloquetReturnData.Block2250.inside
  · exact FloquetReturnData.Block2300.inside
  · exact FloquetReturnData.Block2350.inside

theorem lengths : ∀ b < 48, ∀ i < 50, (steps b i).E.length = 3 := by
  intro b hb
  interval_cases b
  · exact FloquetReturnData.Block0000.lengths
  · exact FloquetReturnData.Block0050.lengths
  · exact FloquetReturnData.Block0100.lengths
  · exact FloquetReturnData.Block0150.lengths
  · exact FloquetReturnData.Block0200.lengths
  · exact FloquetReturnData.Block0250.lengths
  · exact FloquetReturnData.Block0300.lengths
  · exact FloquetReturnData.Block0350.lengths
  · exact FloquetReturnData.Block0400.lengths
  · exact FloquetReturnData.Block0450.lengths
  · exact FloquetReturnData.Block0500.lengths
  · exact FloquetReturnData.Block0550.lengths
  · exact FloquetReturnData.Block0600.lengths
  · exact FloquetReturnData.Block0650.lengths
  · exact FloquetReturnData.Block0700.lengths
  · exact FloquetReturnData.Block0750.lengths
  · exact FloquetReturnData.Block0800.lengths
  · exact FloquetReturnData.Block0850.lengths
  · exact FloquetReturnData.Block0900.lengths
  · exact FloquetReturnData.Block0950.lengths
  · exact FloquetReturnData.Block1000.lengths
  · exact FloquetReturnData.Block1050.lengths
  · exact FloquetReturnData.Block1100.lengths
  · exact FloquetReturnData.Block1150.lengths
  · exact FloquetReturnData.Block1200.lengths
  · exact FloquetReturnData.Block1250.lengths
  · exact FloquetReturnData.Block1300.lengths
  · exact FloquetReturnData.Block1350.lengths
  · exact FloquetReturnData.Block1400.lengths
  · exact FloquetReturnData.Block1450.lengths
  · exact FloquetReturnData.Block1500.lengths
  · exact FloquetReturnData.Block1550.lengths
  · exact FloquetReturnData.Block1600.lengths
  · exact FloquetReturnData.Block1650.lengths
  · exact FloquetReturnData.Block1700.lengths
  · exact FloquetReturnData.Block1750.lengths
  · exact FloquetReturnData.Block1800.lengths
  · exact FloquetReturnData.Block1850.lengths
  · exact FloquetReturnData.Block1900.lengths
  · exact FloquetReturnData.Block1950.lengths
  · exact FloquetReturnData.Block2000.lengths
  · exact FloquetReturnData.Block2050.lengths
  · exact FloquetReturnData.Block2100.lengths
  · exact FloquetReturnData.Block2150.lengths
  · exact FloquetReturnData.Block2200.lengths
  · exact FloquetReturnData.Block2250.lengths
  · exact FloquetReturnData.Block2300.lengths
  · exact FloquetReturnData.Block2350.lengths

theorem initial_identity : (frames 0 0).W = eye := by
  change FloquetAffineBlock0000.W_0000 = eye
  decide +kernel

theorem initial_offset : VecRel (frames 0 0).D (stateList (initialPoint-centers 0 0)) := by
  change VecRel FloquetAffineBlock0000.D_0000
    (stateList (initialPoint-pointCenter FloquetAffineBlock0000.C_0000))
  norm_num [VecRel, stateList, pointCenter, initialPoint, FloquetAffineBlock0000.C_0000,
    FloquetAffineBlock0000.D_0000, atV, Contains, S]

theorem terminal_end : endBox = va (va last.C (FloquetAffine.mv last.W sectionOffsets)) last.D := by
  change endBox = va (va FloquetAffineBlock2350.NC_2399
    (FloquetAffine.mv FloquetAffineBlock2350.NW_2399 sectionOffsets)) FloquetAffineBlock2350.ND_2399
  decide +kernel

theorem terminal_center : centerEndBox = va last.C last.D := by
  change centerEndBox = va FloquetAffineBlock2350.NC_2399 FloquetAffineBlock2350.ND_2399
  decide +kernel

theorem terminal_matrix : last.W = finalW := by
  change FloquetAffineBlock2350.NW_2399 = finalW
  decide +kernel

theorem concrete_if_steps
    (certs : ∀ b < 48, ∀ i < 50,
      StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime) :
    sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime) := by
  exact sharded_floquet_simple frames steps last centers lastCenter joins finish checks certs
    center_rel last_rel inside lengths initial_identity initial_offset terminal_end terminal_center
    terminal_matrix (by norm_num [nominalTime]) (by norm_num [capD, nominalTime])

#print axioms joins
#print axioms checks
#print axioms center_rel
#print axioms last_rel
#print axioms inside
#print axioms lengths
#print axioms initial_identity
#print axioms initial_offset
#print axioms terminal_end
#print axioms terminal_center
#print axioms terminal_matrix
#print axioms concrete_if_steps
end
end FloquetConcreteLedger
end
