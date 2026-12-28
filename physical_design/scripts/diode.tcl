# Protect the reported receiver, preserving the other existing antenna cells.
read_db $::env(INPUT_DB)
set block [ord::get_db_block]
set master [[ord::get_db] findMaster sky130_fd_sc_hd__diode_2]
foreach target $::env(TARGETS) {
    lassign [split $target /] instance pin
    set sink [$block findInst $instance]
    set net [[$sink findITerm $pin] getNet]
    puts "Adding diode for [$net getName] at $target"
    set diode [odb::dbInst_create $block $master ECO_${instance}_$pin]
    $diode setOrient [$sink getOrient]
    lassign [$sink getLocation] x y
    $diode setLocation [expr {$x - [$master getWidth]}] $y
    $diode setPlacementStatus PLACED
    [$diode findITerm DIODE] connect $net
}
global_connect
detailed_placement
check_placement -verbose
write_db $::env(OUTPUT_DB)
