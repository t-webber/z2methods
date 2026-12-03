package inf8503_tp3
import chisel3._
import org.openlca.npy.Npy
import java.io.File

object Loader {

  def load(file: String): Array[Array[Int]] = {
    val npy = Npy.read(new File(file))
    val arr = npy.asDoubleArray()
    val data = arr.data
    val Array(rows, cols) = arr.shape

    val fracbit = 5
    val valbit = 7
    val max = (1 << valbit) - 1
    val scale = 1 << fracbit

    // fortran order
    Array.tabulate(rows, cols) { (i, j) =>
      math.round(data(i + j * rows) * scale).toInt.max(-max - 1).min(max)
    }
  }

}
