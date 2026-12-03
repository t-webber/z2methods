package inf8503_tp3

import chisel3._
import chisel3.simulator.EphemeralSimulator._
import org.openlca.npy.Npy
import java.io.File

object Test extends App {
  def npy(n: String): Array[Double] =
    Npy.read(new File(s"../npy/$n.npy")).asDoubleArray().data()

  def quant(v: Double): Int =
    math.floor(v * 256).toInt.max(0).min(255)

  val ys = npy("y").map(_.toInt)
  val n = ys.length
  val xraw = npy("x")
  val xs = Array.tabulate(n, 400)((k, j) => quant(xraw(k + n * j)))

  var ok = 0
  simulate(new NeuralCore) { dut =>
    for (k <- 0 until n) {
      for (j <- 0 until 400) dut.io.pixels(j).poke(xs(k)(j).U(8.W))
      dut.io.start.poke(true.B)
      dut.clock.step()
      dut.io.start.poke(false.B)
      while (!dut.io.done.peek().litToBoolean) dut.clock.step()
      if (dut.io.pred.peek().litValue.toInt == ys(k)) ok += 1
      dut.clock.step()
      val ll = k + 1
      if (ll % 20 == 0)
        print(f"\rAccuracy: $ok/$ll = ${100.0 * ok / ll}%.2f%% ")
    }
  }
  println("")
}
