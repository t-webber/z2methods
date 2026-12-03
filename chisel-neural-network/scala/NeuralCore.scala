package inf8503_tp3
import chisel3._
import chisel3.util._

object State extends ChiselEnum {
  val Idle, Layer1, Layer2, Done = Value
}

class NeuralCore extends Module {
  // io mock for axi/test
  val io = IO(new Bundle {
    val pixels = Input(Vec(400, UInt(8.W)))
    val start = Input(Bool())
    val done = Output(Bool())
    val pred = Output(UInt(4.W))
  })

  // Load sigmoid
  val sigrom = Sigmoid.rom()

  // load weights
  val t0 = VecInit(
    Loader
      .load("../npy/theta_0.npy")
      .toIndexedSeq
      .map(row => VecInit(row.map(_.S(8.W)).toIndexedSeq))
  )
  val t1 = VecInit(
    Loader
      .load("../npy/theta_1.npy")
      .toIndexedSeq
      .map(row => VecInit(row.map(_.S(8.W)).toIndexedSeq))
  )

  // read inputs
  val infrac = 8
  val xn = 401
  val px = io.pixels.map(p => (0.U(2.W) ## p).asSInt)
  val x = VecInit(((1 << infrac).S(10.W) +: px).toIndexedSeq)

  // state & cursors
  val state = RegInit(State.Idle);
  val i = RegInit(0.U(5.W))
  val j = RegInit(0.U(9.W))
  val acc = RegInit(0.S(32.W))
  val res = RegInit(0.S(32.W))
  val done = RegInit(false.B)

  // layers
  val an = 26
  val bn = 10
  val maxVal = RegInit(0.S(32.W))
  val maxIdx = RegInit(0.U(4.W))
  val bias = (1 << Sigmoid.outFrac).S(9.W)
  val a = RegInit(
    VecInit(
      Seq.tabulate(an)(k => if (k == 0) bias else 0.S)
    )
  )

  switch(state) {
    is(State.Idle) {
      when(io.start) {
        state := State.Layer1
        i := 0.U
        j := 0.U
        acc := 0.S
      }
    }

    is(State.Layer1) {
      val w = RegNext(t0(i)(j))
      val p = RegNext(x(j))
      val prod = RegNext(w * p)
      acc := Mux(j < 2.U, 0.S, acc + prod)
      j := j + 1.U
      when(j === (xn + 2).U) {
        a(i + 1.U) := Sigmoid.call(sigrom, acc >> (5 + 8 - Sigmoid.inFrac))
        j := 0.U
        when(i === (an - 2).U) { i := 0.U; state := State.Layer2 }
          .otherwise { i := i + 1.U }
      }
    }

    is(State.Layer2) {
      val w = RegNext(t1(i(3, 0))(j(4, 0)))
      val p = RegNext(a(j(4, 0)))
      val prod = RegNext(w * p)
      acc := Mux(j < 2.U, 0.S, acc + prod)
      j := j + 1.U
      when(j === (an + 2).U) {
        when(i === 0.U || acc > maxVal) { maxVal := acc; maxIdx := i }
        j := 0.U
        when(i === (bn - 1).U) { state := State.Done }
          .otherwise { i := i + 1.U }
      }
    }

    is(State.Done) {
      state := State.Idle
    }

  }

  // output
  io.pred := maxIdx
  io.done := state === State.Done
}
