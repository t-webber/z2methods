//> using dep "org.openlca:npy:0.0.3"
//> using scala "2.13.12"
//> using dep "org.chipsalliance::chisel:7.16.0"
//> using plugin "org.chipsalliance:::chisel-plugin:7.16.0"
//> using options "-unchecked" "-deprecation" "-language:reflectiveCalls" "-feature" "-Xcheckinit" "-Xfatal-warnings" "-Ywarn-dead-code" "-Ymacro-annotations"

package inf8503_tp3
import chisel3._
import _root_.circt.stage.ChiselStage
import org.openlca.npy.Npy
import java.io.File

class NeuralFPGA extends Module {

  // copied AXI setup code
  val sAxis = Wire(new AxiStreamSlaveIO(8))
  IO(new AxiStreamExternalIO(8)).suggestName("s_axis").connect(sAxis)
  val mAxis = Wire(new AxiStreamMasterIO(8))
  IO(Flipped(new AxiStreamExternalIO(8))).suggestName("m_axis").connect(mAxis)
  val streamFinished = RegInit(false.B)

  sAxis.tready := true.B
  mAxis.data.tvalid := false.B
  mAxis.data.tlast := false.B
  mAxis.data.tdata := 0.U
  mAxis.data.tkeep := "b1".U

  // read inputs
  val xn = 400
  val x = RegInit(VecInit(Seq.fill(xn)(0.U(8.W))))
  val xi = RegInit(0.U(9.W))

  when(sAxis.data.tvalid) {
    x(xi) := sAxis.data.tdata
    xi := xi + 1.U
    when(sAxis.data.tlast) {
      streamFinished := true.B
      xi := 0.U
    }
  }

  // compute
  val core = Module(new NeuralCore)
  for (i <- 0 until 400) core.io.pixels(i) := x(i)

  core.io.start := streamFinished
  when(streamFinished) {
    streamFinished := false.B
  }

  when(core.io.done) {
    mAxis.data.tdata := core.io.pred
    mAxis.data.tvalid := true.B
    mAxis.data.tlast := true.B
  }
}

// make verilog (copied)
object NeuralFPGA extends App {
  ChiselStage.emitSystemVerilogFile(
    new NeuralFPGA,
    firtoolOpts = Array("-disable-all-randomization", "-strip-debug-info")
  )
}
