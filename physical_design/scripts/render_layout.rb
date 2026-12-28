# Invoke KLayout with -b -r script -rd file=... -rd output=...
layout = RBA::Layout.new
layout.read($file)
top = layout.top_cell
puts "#{top.name} | #{top.dbbox.to_s} um | #{layout.cells} definitions | #{layout.layers} layers"
raise "Wrong top" unless top.name == ($expected || "nexus_fp4_top")
view = RBA::LayoutView.new
view.load_layout($file,0)
view.max_hier
view.zoom_fit
view.save_image($output,1400,1400)
