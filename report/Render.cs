using System;
using System.IO;
using System.Data;
using System.Data.SqlClient;
using Microsoft.Reporting.WinForms;
class Render {
    static void Main(string[] args) {
        var start=DateTime.ParseExact(args[0],"yyyy-MM-dd",null);
        var stop=DateTime.ParseExact(args[1],"yyyy-MM-dd",null);
        int customer=int.Parse(args[2]);
        if(stop<=start) throw new ArgumentException("Invalid period");
        var table=new DataTable();
        using(var db=new SqlConnection(@"Server=.\SQL2022;Database=AtlasSalesDW;Integrated Security=true"))
        using(var cmd=db.CreateCommand()){
            cmd.CommandText=File.ReadAllText("report/customers.sql");
            cmd.Parameters.AddWithValue("@Start",start);
            cmd.Parameters.AddWithValue("@Stop",stop);
            cmd.Parameters.AddWithValue("@Customer",customer);
            using(var adapter=new SqlDataAdapter(cmd)) adapter.Fill(table);
        }
        if(table.Rows.Count==0) throw new Exception("No matching rows");
        Console.WriteLine(table.Compute("sum(Sales)",""));
        using(var report=new LocalReport()){
            report.ReportPath="report/Customers.rdl";
            report.DataSources.Add(new ReportDataSource("Clients",table));
            report.SetParameters(new ReportParameter[]{new ReportParameter("Start",args[0]),new ReportParameter("Stop",args[1]),new ReportParameter("Customer",args[2])});
            File.WriteAllBytes("data/raw/Customers.pdf",report.Render("PDF"));
        }
    }
}
