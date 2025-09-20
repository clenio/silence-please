class SilencePlease < Formula
  desc "CLI white noise player for concentration"
  homepage "https://github.com/clenio/silence-please"
  url "https://github.com/clenio/silence-please/archive/v1.0.0.tar.gz"
  sha256 "REPLACE_WITH_ACTUAL_SHA256"
  license "MIT"

  depends_on "python@3.9"

  resource "pygame" do
    url "https://files.pythonhosted.org/packages/source/p/pygame/pygame-2.5.2.tar.gz"
    sha256 "c1b89eb5d539e7ac5cf75513125fb5f2f0a2d918b1fd9e0b1b6ad6c259bf7422"
  end

  def install
    # Create the target directory
    libexec.install Dir["*"]
    
    # Install Python dependencies
    venv = virtualenv_create(libexec, "python3")
    venv.pip_install resource("pygame")
    
    # Create wrapper script
    (bin/"silence-please").write <<~EOS
      #!/bin/bash
      exec "#{libexec}/bin/python" "#{libexec}/silence-please.py" "$@"
    EOS
    
    # Make it executable
    chmod 0755, bin/"silence-please"
    
    # Install audio files
    audio_dir = "#{Dir.home}/.silence-please/audio"
    system "mkdir", "-p", audio_dir
    system "cp", Dir[libexec/"audio/*.mp3"], audio_dir
  end

  test do
    system "#{bin}/silence-please", "list"
  end
end