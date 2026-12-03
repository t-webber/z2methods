// Package et imports
package inf8503_tp3
import chisel3._

// Définition des interfaces AXI-Stream

// Signaux de données
class AxiStreamData(width: Int) extends Bundle {
  val tdata = UInt(width.W)
  val tkeep = UInt((width / 8).W)
  val tvalid = Bool()
  val tlast = Bool()
}

// Interface maître
class AxiStreamMasterIO(width: Int) extends Bundle {
  val data = Output(new AxiStreamData(width))
  val tready = Input(Bool())
}

// Interface esclave
class AxiStreamSlaveIO(width: Int) extends Bundle {
  val data = Input(new AxiStreamData(width))
  val tready = Output(Bool())
}

// Wrapper final, avec connexion entre maître et esclave
class AxiStreamExternalIO(width: Int) extends Bundle {
  val tdata = Input(UInt(width.W))
  val tkeep = Input(UInt((width / 4).W))
  val tvalid = Input(Bool())
  val tlast = Input(Bool())
  val tready = Output(Bool())

  def connect(in: AxiStreamMasterIO): Unit = {
    tdata := in.data.tdata
    tkeep := in.data.tkeep
    tvalid := in.data.tvalid
    tlast := in.data.tlast
    in.tready := tready
  }

  def connect(in: AxiStreamSlaveIO): Unit = {
    in.data.tdata := tdata
    in.data.tkeep := tkeep
    in.data.tvalid := tvalid
    in.data.tlast := tlast
    tready := in.tready
  }
}
