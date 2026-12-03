package inf8503_tp3
import chisel3._

object Sigmoid {
  val sigIn = 8 // ROM 2^16
  val outFrac = 7 // compat avec a sur 8 bit
  val rLog = math
    .ceil(math.log(outFrac * math.log(2)) / math.log(2))
    .toInt // 3, i.e. [-8, 8]
  val inFrac = sigIn - 1 - rLog
  val half = 1 << (sigIn - 1)

  val table = Seq.tabulate(1 << sigIn) { i =>
    val z = (i - half).toDouble / (1 << inFrac)
    math.min((1 << outFrac) / (1 + math.exp(-z)), (1 << outFrac) - 1).toInt
  }

  def rom() = VecInit(table.map(_.U(outFrac.W)))

  def call(rom: Vec[UInt], v: SInt) = {
    val c =
      Mux(v > (half - 1).S, (half - 1).S, Mux(v < (-half).S, (-half).S, v))
    val addr = (c + half.S).asUInt(sigIn - 1, 0)
    (0.U(1.W) ## rom(addr)).asSInt
  }
}
